clc
clear

% ==== external uniform magnetic field frequency =========
% PLEASE investigate CNN / DL with 500, 5kHz, 50kHz and 500kHz 
frequency = 500; 

% ====== mag field calculatoin without shield ============
Mag_field_without_shield = WITHOUT_Electromagnetic_shield_function(frequency);

% ======== optimization ==================================
% GA parameters:
maxgen = 5;
popsize = 10;

[BEST_shape, Highest_shielding_factor_S] = GAcontinuous(maxgen, popsize, frequency, Mag_field_without_shield); %calculates the best shape

% ===== mag fiedl calculation with best shape =============
[Mag_field_with_shield, final_Comsol_model] = Electromagnetic_shield_BEST_shape_function(BEST_shape,frequency);

% ========== mph file save ================================
filename = ['final_Comsol_model_freq_',num2str(frequency),'_maxgen_',num2str(maxgen)];
mphsave(final_Comsol_model,filename)