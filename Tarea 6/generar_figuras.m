%% generar_figuras.m
% Genera las figuras y tablas para el reporte del controlador difuso de
% iluminación adaptativa (LDR + HC-SR04 -> LED PWM).
%
% Ejecútalo desde la carpeta del proyecto, donde están:
%   fis_luz.fis          (diseño Mamdani)
%   fis_luz_sugeno.fis   (versión implementada en el Arduino)
%   control_fuzzy.slx    (modelo de Simulink)
%
% Si registraste datos del Scope con el nombre "datos" (Structure With Time),
% también genera la gráfica de la prueba experimental.
% Todo se guarda en la subcarpeta "figuras".

close all; clc

carpeta = 'figuras';
if ~exist(carpeta,'dir'), mkdir(carpeta); end
guardar = @(nombre) exportgraphics(gcf, fullfile(carpeta,[nombre '.png']), 'Resolution', 300);

fisM = readfis('fis_luz.fis');
fisS = readfis('fis_luz_sugeno.fis');

%% 1. Estructura del sistema difuso
figure; plotfis(fisS);
guardar('01_estructura_fis');

%% 2. Funciones de membresía
figure; plotmf(fisS,'input',1); title('Entrada: luz ambiente (%)');
guardar('02_mf_luz');

figure; plotmf(fisS,'input',2); title('Entrada: distancia (cm)');
guardar('03_mf_distancia');

figure; plotmf(fisM,'output',1); title('Salida (diseño Mamdani): brillo PWM');
guardar('04_mf_brillo_mamdani');

% En Sugeno la salida son constantes: se guardan como tabla
mfsS = fisS.Outputs(1).MembershipFunctions;
nombres = string({mfsS.Name})';
valores = arrayfun(@(m) m.Parameters(end), mfsS)';
Tsal = table(nombres, valores, 'VariableNames', {'Nivel','Valor_PWM'});
disp('Salidas constantes del sistema Sugeno:'); disp(Tsal)
writetable(Tsal, fullfile(carpeta,'salidas_sugeno.csv'));

%% 3. Base de reglas
reglas = string(showrule(fisS));
disp('Reglas:'); disp(reglas)
writelines(reglas, fullfile(carpeta,'reglas.txt'));

%% 4. Superficies de control (Mamdani vs. Sugeno)
opt = gensurfOptions('NumGridPoints',31);

figure; gensurf(fisM,opt); title('Superficie de control: Mamdani');
guardar('05_superficie_mamdani');

figure; gensurf(fisS,opt); title('Superficie de control: Sugeno (implementada)');
guardar('06_superficie_sugeno');

%% 5. Casos de prueba (valores que mediste con los sensores)
casos = [25 15; 25 180; 69 15; 69 180; 85 15; 85 180; 50 75];
escenario = ["LDR tapada, persona cerca"; "LDR tapada, sin persona";
             "Luz del cuarto, persona cerca"; "Luz del cuarto, sin persona";
             "Lámpara, persona cerca"; "Lámpara, sin persona";
             "Luz media, distancia media"];
brilloM = evalfis(fisM, casos);
brilloS = evalfis(fisS, casos);
T = table(escenario, casos(:,1), casos(:,2), round(brilloM,1), round(brilloS,1), ...
    'VariableNames', {'Escenario','Luz_pct','Distancia_cm','Brillo_Mamdani','Brillo_Sugeno'});
disp('Casos de prueba:'); disp(T)
writetable(T, fullfile(carpeta,'casos_prueba.csv'));

%% 6. Imagen del modelo de Simulink
if exist('control_fuzzy.slx','file')
    load_system('control_fuzzy');
    print('-scontrol_fuzzy', '-dpng', fullfile(carpeta,'07_modelo_simulink.png'));
else
    disp('No se encontró control_fuzzy.slx: se omite la imagen del modelo.');
end

%% 7. Prueba experimental (datos registrados del Scope)
if exist('datos','var')
    t = datos.time - datos.time(1);
    etiquetas = ["Luz (%)", "Distancia (cm)", "Brillo PWM"];
    figure('Position',[100 100 900 700]);
    tl = tiledlayout(3,1,'TileSpacing','compact');
    for k = 1:3
        nexttile
        plot(t, squeeze(datos.signals(k).values), 'LineWidth', 1);
        grid on; ylabel(etiquetas(k));
    end
    xlabel('Tiempo (s)');
    title(tl, 'Prueba experimental del controlador difuso');
    guardar('08_prueba_experimental');
else
    disp('No hay variable "datos": registra el Scope para generar la gráfica experimental.');
end

disp(['Listo. Archivos guardados en: ' fullfile(pwd, carpeta)]);
