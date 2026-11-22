%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
function H = solenoid_femm(Hide, L, Ro, NC, Io, NP)
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%
% Przykladowe wywolanie:
%
%   H = solenoid_femm(1, 100, 100, 4, [1,1,1,1], 50);
%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Wyjscie:
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%
%   H - rozklad natezenia pola magnetycznego na osi z (r=0) w przedziale
%       <-L, L> (liczba punktow jest rowna NP)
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
%   L  - (mm) okresla zakres obliczania pola magnetetycznego na osi z [-L,L]
%   Ro - (mm) promien solenoidu 
%   NC - liczba cewek 
%   Io - (A) wektor pradow przypisanych do cewek Io(1:NC)
%   NP - liczba punktow, w ktorych obliczane jest pole H na osi z
%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% femm implementation
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

Sca = 3;

fem_name = sprintf('solenoid_NC=%02d.fem',NC);

openfemm(Hide);    % Initiate the package

newdocument(0);    % Create the magnetostatic document

% Define the problem type:
%
%	mi probdef(freq, units, type, precision, depth, minangle, (acsolver)) 
%
%	units     : inches, millimeters, centimeters, mils, meters, micrometers
%   type      : planar, axi
%	precision : precision required by the solver, e.g. 1E-8
%	depth     : planar -> depth of the problem (0 for axisymmetric problems)
%   minangle  : represents the minimum angle constraint sent to the mesh generator, e.g 30°
%	(acsolver): AC problems -> 0 for successive approximation, 1 for Newton
%

mi_probdef(0, 'millimeters', 'axi', 1E-8, 0, 30);

% Define geometry **********************************************************

% Region of the analysis - half-circle of radius 5*Ro

mi_drawarc([0 -Sca*L; 0 Sca*L], 180, Ro/10);
mi_addsegment([0 -Sca*L; 0 Sca*L]);

% Solenoid

if NC>1
    dz = 2*L/(NC-1);
    Zi = -L:dz:L;
else
    dz = 0;
    Zi = 0;
end

for i=1:NC
    mi_addnode(Ro, Zi(i));
end

% Rectangle near axis to make mesh a bit finer

mi_drawrectangle([0 -1.25*L; Ro/4 1.25*L]);

% Rectangle around solenoid to make mesh a bit finer

mi_drawrectangle([Ro-Ro/8 -1.25*L; Ro+Ro/8 1.25*L]);

% Define material domains **************************************************

mi_addblocklabel(2*Ro,0);     % Air
mi_addblocklabel(Ro/8,0);     % Air near axis
mi_addblocklabel(Ro-Ro/16,0); % Air near solenoid

% Define an "asymptotic boundary condition" property. This will mimic
% an "open" solution domain

muo = pi*4.e-7;

mi_addboundprop('Asymptotic', 0, 0, 0, 0, 0, 0, 1/(muo*(Sca*L*1E-3)), 0, 2);

% Apply the "Asymptotic" boundary condition to the arc defining the
% boundary of the solution region

mi_selectarcsegment(Sca*L,0);
mi_setarcsegmentprop(Ro/10, 'Asymptotic', 0, 0);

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
 

%               0      1  2  3   4        5  6  7  8  9 10 11 
mi_addmaterial('Air',  1, 1, 0,  0,       0, 0, 0, 1, 0, 0, 0);

for i=1:NC
    cname = sprintf('Coil%03d',i);
    mi_addpointprop(cname, 0, Io(i));
    mi_selectnode(Ro, Zi(i));
    mi_setnodeprop(cname,i);
    mi_clearselected;
end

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
mi_selectlabel(2*Ro,0);
mi_setblockprop('Air', 0, Ro/10, '<None>', 0, 0, 0);
mi_clearselected;

mi_selectlabel(Ro/8,0);
mi_setblockprop('Air', 0, Ro/8/10, '<None>', 0, 0, 0);
mi_clearselected;

mi_selectlabel(Ro-Ro/16,0);
mi_setblockprop('Air', 0, Ro/8/10, '<None>', 0, 0, 0);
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

% Plot magnetic flux density on the axis

zrange = -L:(2*L)/NP:L;
B      = zeros(1,length(zrange));

B = mo_getb(B,zrange);

H = B/muo;

closefemm;         % Shut down femm

return
end