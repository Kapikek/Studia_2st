%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
function  Bii = ekran_femm(Hide, sigma, R1, d, Theta0, freq)
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%
% Przykladowe wywolanie:
%
%   Bi = ekran_femm(1, 58, 50, 1, 60, 50);
%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Wyjscie:
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%
%   Boo - wzgledna wartosc indukcji pola magnetycznego w punkcie (0,0)
%         (w stosunku do jednorodnego pola zewnetrznego Bo)
%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Parametry wejsciowe:
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%
%   Hide - 1/0 schowaj/pokaz okno robocze femm. 
%          Gdy Hide==0 to program pokazuje okno femm i wstrzymuje dzialanie
%          Matlaba. Mozna wtedy interakcyjnie, uzywajac GUI wyrysowac siatke,
%          linie pola, rozklad |B|, strzalki obrazujace rozklad B, itd. 
%          Kontynuacja dzialania programu wymaga klikniecia dowolnego 
%          klawisza gdy uaktywnimy okno Matlaba.
%
%   sigma  - (MS/m) konduktywnosc ekranu
%   R1     - (mm) promien wewnetrzny ekranu sferycznego
%   d      - (mm) grubosc ekranu sferycznego
%   Theta0 - (°) kat rozwarcia ekranu
%   freq   - (Hz) czestotliwosc pola zewnetrznego
%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% femm implementation
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

R2 = R1 + d;

Bo = 1; % external magnetic flux density

Sca = 3;

fem_name = sprintf('Ekran_T=%03d.fem',Theta0);

openfemm(Hide);    % Initiate the package

newdocument(0);    % Create the magnetostatic document

% Define the problem type:
%
%	mi probdef(freq, units, type, precision, depth, minangle, (acsolver)) 
%
%	units     : 'inches', 'millimeters', 'centimeters', 'mils', 'meters',
%               'micrometers'
%   type      : 'planar', 'axi'
%	precision : precision required by the solver, e.g. 1E-8
%	depth     : planar -> depth of the problem (0 for axisymmetric problems)
%   minangle  : represents the minimum angle constraint sent to the mesh 
%               generator, e.g 30°
%	(acsolver): AC problems -> 0 for successive approximation, 1 for Newton
%

mi_probdef(freq, 'millimeters', 'axi', 1E-8, 0, 30);

% Define geometry **********************************************************

% Region of the analysis - rectangle Sca*R2

mi_drawrectangle([0 -Sca*R2; Sca*R2 Sca*R2]);

% Shield: sphere with hole

T1 = -Theta0/2;
T2 = -T1;

r1s = R1*cosd(T1);
z1s = R1*sind(T1);

r2s = R2*cosd(T1);
z2s = R2*sind(T1);

r1e = R1*cosd(T2);
z1e = R1*sind(T2);

r2e = R2*cosd(T2);
z2e = R2*sind(T2);

mi_drawarc([r2s z2s; r2e z2e], Theta0, (R2-R1)/5);
mi_drawarc([r1s z1s; r1e z1e], Theta0, (R2-R1)/5);
mi_addsegment([r1e z1e; r2e z2e]);
mi_addsegment([r1s z1s; r2s z2s]);

% Rectangle near axis to make mesh a bit finer
if Theta0 == 180
    mi_drawrectangle([0 -R1*0.5; R1/8 R1*0.5]);
else
    mi_drawrectangle([0 z1s; R1/8 z1e]);
end

% Define material domains **************************************************

mi_addblocklabel((R1+R2)*0.5,0); % Shield
mi_addblocklabel((Sca+1)*R2*0.5,0);  % Air
mi_addblocklabel(R1/16,0);       % Air near axis

if Theta0==180
    mi_addblocklabel(R1*0.5,0); % Air inside shield
end

% Boundary conditions

muo = pi*4.e-7;

mi_addboundprop('Mixed', 0, 0, 0, 0, 0, 0, 1/muo, Bo*Sca*R2*1E-3/muo, 2);

% Apply boundary conditions to the proper segments

mi_selectsegment(Sca*R2,0);
mi_setsegmentprop('Mixed', R1/5, 0, 0, 0);

% Add some materials properties
%
%   mi addmaterial("materialname", mu_x, mu_y, H_c, J, Cduct, Lam d, Phi_hmax
%                  lam_fill, LamType, Phi_hx, Phi_hy, NStrands, WireD)
%
% 0 "materialname"
% 1	mu_x		Relative permeability in the x- or r-direction.
% 2	mu_y		Relative permeability in the y- or z-direction.
% 3	H_c			Permanent magnet coercivity in Amps/Meter.
% 4	J			Real Applied source current density in Amps/mm2.
% 5	Cduct		Electrical conductivity of the material in MS/m.
% 6	Lam_d		Lamination thickness in millimeters.
% 7	Phi_hmax	Hysteresis lag angle in degrees, used for nonlinear BH curves.
% 8	Lam_fill 	Fraction of the volume occupied per lamination that is actually 
%				filled with iron (Note that this parameter defaults to 1 the femme 
%				preprocessor dialog box because, by default, iron completely 
%				fills the volume)
% 9	Lamtype		Set to
%					0 - Not laminated or laminated in plane 
%					1 - laminated x or r
%					2 - laminated y or z
%					3 - Magnet wire
%					4 - Plain stranded wire
%					5 - Litz wire
%					6 - Square wire
%10	Phi_hx		Hysteresis lag in degrees in the x-direction for linear problems.
%11	Phi_hy		Hysteresis lag in degrees in the y-direction for linear problems.
%12	NStrands	Number of strands in the wire build. Should be 1 for Magnet or Square wire.
%13	WireD		Diameter of each wire constituent strand in millimeters.
 

%               0         1  2  3   4        5  6  7  8  9 10 11 
mi_addmaterial('Air',     1, 1, 0,  0,       0, 0, 0, 1, 0, 0, 0);
mi_addmaterial('Shield',  1, 1, 0,  0,   sigma, 0, 0, 1, 0, 0, 0);


% Apply the materials to the appropriate block labels

%	mi setblockprop("blockname", automesh, meshsize, 
%					"incircuit", magdirection, group, turns)
%
%	Block property "blockname"
%	automesh: 0 = mesher defers to mesh size constraint defined in meshsize, 
%             1 = mesher automatically chooses the mesh density
%	meshsize: size constraint on the mesh in the block marked by this label
%	
%	Block is a member of the circuit named "incircuit"
%	
%	The magnetization is directed along an angle in measured in degrees 
%   denoted by the parameter magdirection.
%	Alternatively, magdirection can be a string containing a formula that 
%	prescribes the magnetization direction as a function of element position.
%	In this formula thetaand Rdenotes the angle in degrees of a line 
%	connecting the center each element with the origin and the length of 
%	this line, respectively; x and y denote the x- and y-position of the 
%	center of the each element. For axisymmetric problems, r and z should be
%	used in place of xand y.
%
%	A member of group number group
%
%	The number of turns associated with this label is denoted by turns.

% Air
mi_selectlabel((Sca+1)*R2*0.5,0);
mi_setblockprop('Air', 0, R1/5, '<None>', 0, 0, 0);
mi_clearselected;

mi_selectlabel(R1/16,0);
mi_setblockprop('Air', 0, R1/8/5, '<None>', 0, 0, 0);
mi_clearselected;

if Theta0 == 180
    mi_selectlabel(R1*0.5,0);
    mi_setblockprop('Air', 0, R1/5, '<None>', 0, 0, 0);
    mi_clearselected;
end
% Shield
mi_selectlabel((R1+R2)*0.5,0);
mi_setblockprop('Shield', 0, (R2-R1)/10, '<None>', 0, 0, 0);
mi_clearselected;

% Now, the finished input geometry can be displayed.

mi_zoomnatural;

% We have to give the geometry a name before we can analyze it.

mi_saveas(fem_name);

% Now,analyze the problem and load the solution when the analysis is finished

mi_analyze(Hide);
mi_loadsolution;

if Hide==0
    pause;
end

% Calculate magnetic flux density at 0,0

B00 = mo_getb(0,0);
BUN = mo_getb(0.999*Sca*R2,0.999*Sca*R2);

Bii = abs(B00(2))/abs(BUN(2));

closefemm;         % Shut down femm

return
end