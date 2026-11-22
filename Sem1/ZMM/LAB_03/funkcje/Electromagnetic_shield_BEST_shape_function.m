function [Mag_field, final_model] = Electromagnetic_shield_BEST_shape_function(RRR, frequency)

Points(1,1) = RRR(1);
Points(1,2) = RRR(2);
Points(1,3) = RRR(3);
Points(1,4) = RRR(4);

Points(2,1) = RRR(5);
Points(2,2) = RRR(6);
Points(2,3) = RRR(7);
Points(2,4) = RRR(8);
%plot(przesuniecie_x,przesuniecie_y,'xr');
%hold on
%clear all
clc
d = 0.001; % grubosc ekranu

D_Pole_pow = 0.1; %zadeklarowane pole powierzchni
Pole_pow =0;

N=200;
% Points(1,:) = wsp_x;
% Points(2,:) = wsp_y;
% ==== Generating Bezier Curves with points X1 ====================
% ==== Plots N points (saved in X1 vector) on the Bezier curve with control points in "Points"

n = length(Points(1,:));       % number of control points
a = 0:(1/(N-1)):1;             % parameter values along the Bezier curve
I = (0:(n-1))'*ones(1,N);      % matrix of index values
P = ones(n,1)*a;               % matrix of probabilities
A = mybinopdf(I,n-1,P);          % weights for control points
XX1 = Points*A;                  % points on the Bezier curve

% === Bezier curve length comparision with Declared ========
i=1;
xz0=0.02;
xz1=0.16;
yz0=-0.16;
yz1=-0.02;

JestOK=true;
while (Pole_pow < D_Pole_pow) && (i<length(XX1(1,:)))
       Pole_pow = Pole_pow + pi*sqrt((XX1(2,i+1)-XX1(2,i))^2+(XX1(1,i+1)-XX1(1,i))^2)*(XX1(1,i)+XX1(1,i+1));
       X1(:,i)=XX1(:,i);
       if (...
               (X1(1,i)>xz0) &&...
               (X1(1,i)<xz1) &&...
               (X1(2,i)>yz0) &&...
               (X1(2,i)<yz1))
           JestOK=false;
           break;
       end
       i = i+1;
end;

if (min(X1(1,:)) < 0) || (JestOK==false)
   Mag_field = 1e6;
else

i=i-1;

%=== dolozenie drugiej polowki symetrycznej ==

for k = 1:(i-1)
    
    X1(1,i+k)=X1(1,i-k);
    X1(2,i+k)=2*X1(2,i)-X1(2,i-k);
end

%============================================
x_q = X1(1,:);
y_q = X1(2,:);

%== obliczanie drugiej krzywej o odleglosci d
clear i
for i=1:length(x_q)-1
    
    mi(i) = d/(sqrt((x_q(i+1)-x_q(i))^2+(y_q(i+1)-y_q(i))^2));
    
    x_0(i) = mi(i)*(y_q(i)-y_q(i+1)) + x_q(i);
    y_0(i) = mi(i)*(x_q(i+1)-x_q(i)) + y_q(i);
 
end


clear i
for i=1:length(x_q)-2
      delta(i) = (x_q(i+1)-x_q(i))*(y_q(i+1)-y_q(i+2))- ...
                 (x_q(i+1)-x_q(i+2))*(y_q(i+1)-y_q(i));             
    
      lambda(i) = ((x_0(i+1)-x_0(i))*(y_q(i+1)-y_q(i+2))-...
                  ((x_q(i+1)-x_q(i+2))*(y_0(i+1)-y_0(i))))/delta(i);
end

clear i
for i=1:length(x_q)-2
      x2_q(i) = lambda(i)*(x_q(i+1)-x_q(i)) + x_0(i);
      y2_q(i) = lambda(i)*(y_q(i+1)-y_q(i)) + y_0(i);
end

idx=1;
for i=1:length(x2_q)
      X(1,idx)=x2_q(i);
      X(2,idx)=y2_q(i);
      idx=idx+1;
end

idxx=0;
for i=1:length(x_q)-1
      X(1,idx)=x_q(length(x_q)-idxx);
      X(2,idx)=y_q(length(y_q)-idxx);
      idxx = idxx+1;
      idx=idx+1;
end

    %% ================ COMSOL ===============================================

    import com.comsol.model.*
    import com.comsol.model.util.*

    model = ModelUtil.create('Model');

    model.component.create('comp1', true);

    model.component('comp1').geom.create('geom1', 2);
    model.component('comp1').geom('geom1').axisymmetric(true);

    model.component('comp1').mesh.create('mesh1');

    model.component('comp1').geom('geom1').create('r1', 'Rectangle');
    model.component('comp1').geom('geom1').feature('r1').set('pos', [0 -0.5]);
    model.component('comp1').geom('geom1').feature('r1').set('size', [0.5 1]);
    model.component('comp1').geom('geom1').create('pol1', 'Polygon');
    model.component('comp1').geom('geom1').feature('pol1').set('x',X(1,:));
    model.component('comp1').geom('geom1').feature('pol1').set('y',X(2,:));
    model.component('comp1').geom('geom1').run;

    model.component('comp1').material.create('mat1', 'Common');
    model.component('comp1').material.create('mat2', 'Common');
    model.component('comp1').material('mat1').propertyGroup('def').func.create('eta', 'Piecewise');
    model.component('comp1').material('mat1').propertyGroup('def').func.create('Cp', 'Piecewise');
    model.component('comp1').material('mat1').propertyGroup('def').func.create('rho', 'Analytic');
    model.component('comp1').material('mat1').propertyGroup('def').func.create('k', 'Piecewise');
    model.component('comp1').material('mat1').propertyGroup('def').func.create('cs', 'Analytic');
    model.component('comp1').material('mat1').propertyGroup('def').func.create('an1', 'Analytic');
    model.component('comp1').material('mat1').propertyGroup('def').func.create('an2', 'Analytic');
    model.component('comp1').material('mat1').propertyGroup.create('RefractiveIndex', 'Refractive index');
    model.component('comp1').material('mat1').propertyGroup.create('NonlinearModel', 'Nonlinear model');
    model.component('comp1').material('mat1').propertyGroup.create('idealGas', 'Ideal gas');
    model.component('comp1').material('mat1').propertyGroup('idealGas').func.create('Cp', 'Piecewise');
    model.component('comp1').material('mat2').selection.set([2]);
    model.component('comp1').material('mat2').propertyGroup.create('Enu', 'Young''s modulus and Poisson''s ratio');
    model.component('comp1').material('mat2').propertyGroup.create('linzRes', 'Linearized resistivity');

    model.component('comp1').physics.create('mf', 'InductionCurrents', 'geom1');
    model.component('comp1').physics('mf').create('scu1', 'SurfaceCurrent', 1);

    % ====================
    idx = mphselectbox(model, 'geom1',[0.4 0.6;-0.6,0.6],'boundary');
    % ====================

    model.component('comp1').physics('mf').feature('scu1').selection.set(idx);
    model.component('comp1').physics('mf').create('pmc1', 'PerfectMagneticConductor', 1);
    model.component('comp1').physics('mf').feature('pmc1').selection.set([2 3]);

    model.component('comp1').mesh('mesh1').create('ftri1', 'FreeTri');

    model.component('comp1').view('view1').axis.set('xmin', -0.06861943006515503);
    model.component('comp1').view('view1').axis.set('xmax', 0.368619441986084);
    model.component('comp1').view('view1').axis.set('ymin', -0.3225000202655792);
    model.component('comp1').view('view1').axis.set('ymax', 0.17250001430511475);

    model.component('comp1').material('mat1').label('Air');
    model.component('comp1').material('mat1').set('family', 'air');
    model.component('comp1').material('mat1').propertyGroup('def').func('eta').set('arg', 'T');
    model.component('comp1').material('mat1').propertyGroup('def').func('eta').set('pieces', {'200.0' '1600.0' '-8.38278E-7+8.35717342E-8*T^1-7.69429583E-11*T^2+4.6437266E-14*T^3-1.06585607E-17*T^4'});
    model.component('comp1').material('mat1').propertyGroup('def').func('eta').set('argunit', 'K');
    model.component('comp1').material('mat1').propertyGroup('def').func('eta').set('fununit', 'Pa*s');
    model.component('comp1').material('mat1').propertyGroup('def').func('Cp').set('arg', 'T');
    model.component('comp1').material('mat1').propertyGroup('def').func('Cp').set('pieces', {'200.0' '1600.0' '1047.63657-0.372589265*T^1+9.45304214E-4*T^2-6.02409443E-7*T^3+1.2858961E-10*T^4'});
    model.component('comp1').material('mat1').propertyGroup('def').func('Cp').set('argunit', 'K');
    model.component('comp1').material('mat1').propertyGroup('def').func('Cp').set('fununit', 'J/(kg*K)');
    model.component('comp1').material('mat1').propertyGroup('def').func('rho').set('expr', 'pA*0.02897/R_const[K*mol/J]/T');
    model.component('comp1').material('mat1').propertyGroup('def').func('rho').set('args', {'pA' 'T'});
    model.component('comp1').material('mat1').propertyGroup('def').func('rho').set('fununit', 'kg/m^3');
    model.component('comp1').material('mat1').propertyGroup('def').func('rho').set('argunit', {'Pa' 'K'});
    model.component('comp1').material('mat1').propertyGroup('def').func('rho').set('plotargs', {'pA' '101325' '101325'; 'T' '273.15' '293.15'});
    model.component('comp1').material('mat1').propertyGroup('def').func('k').set('arg', 'T');
    model.component('comp1').material('mat1').propertyGroup('def').func('k').set('pieces', {'200.0' '1600.0' '-0.00227583562+1.15480022E-4*T^1-7.90252856E-8*T^2+4.11702505E-11*T^3-7.43864331E-15*T^4'});
    model.component('comp1').material('mat1').propertyGroup('def').func('k').set('argunit', 'K');
    model.component('comp1').material('mat1').propertyGroup('def').func('k').set('fununit', 'W/(m*K)');
    model.component('comp1').material('mat1').propertyGroup('def').func('cs').set('expr', 'sqrt(1.4*R_const[K*mol/J]/0.02897*T)');
    model.component('comp1').material('mat1').propertyGroup('def').func('cs').set('args', {'T'});
    model.component('comp1').material('mat1').propertyGroup('def').func('cs').set('fununit', 'm/s');
    model.component('comp1').material('mat1').propertyGroup('def').func('cs').set('argunit', {'K'});
    model.component('comp1').material('mat1').propertyGroup('def').func('cs').set('plotargs', {'T' '273.15' '373.15'});
    model.component('comp1').material('mat1').propertyGroup('def').func('an1').set('funcname', 'alpha_p');
    model.component('comp1').material('mat1').propertyGroup('def').func('an1').set('expr', '-1/rho(pA,T)*d(rho(pA,T),T)');
    model.component('comp1').material('mat1').propertyGroup('def').func('an1').set('args', {'pA' 'T'});
    model.component('comp1').material('mat1').propertyGroup('def').func('an1').set('fununit', '1/K');
    model.component('comp1').material('mat1').propertyGroup('def').func('an1').set('argunit', {'Pa' 'K'});
    model.component('comp1').material('mat1').propertyGroup('def').func('an1').set('plotargs', {'pA' '101325' '101325'; 'T' '273.15' '373.15'});
    model.component('comp1').material('mat1').propertyGroup('def').func('an2').set('funcname', 'muB');
    model.component('comp1').material('mat1').propertyGroup('def').func('an2').set('expr', '0.6*eta(T)');
    model.component('comp1').material('mat1').propertyGroup('def').func('an2').set('args', {'T'});
    model.component('comp1').material('mat1').propertyGroup('def').func('an2').set('fununit', 'Pa*s');
    model.component('comp1').material('mat1').propertyGroup('def').func('an2').set('argunit', {'K'});
    model.component('comp1').material('mat1').propertyGroup('def').func('an2').set('plotargs', {'T' '200' '1600'});
    model.component('comp1').material('mat1').propertyGroup('def').set('thermalexpansioncoefficient', '');
    model.component('comp1').material('mat1').propertyGroup('def').set('molarmass', '');
    model.component('comp1').material('mat1').propertyGroup('def').set('bulkviscosity', '');
    model.component('comp1').material('mat1').propertyGroup('def').set('thermalexpansioncoefficient', {'alpha_p(pA,T)' '0' '0' '0' 'alpha_p(pA,T)' '0' '0' '0' 'alpha_p(pA,T)'});
    model.component('comp1').material('mat1').propertyGroup('def').set('molarmass', '0.02897[kg/mol]');
    model.component('comp1').material('mat1').propertyGroup('def').set('bulkviscosity', 'muB(T)');
    model.component('comp1').material('mat1').propertyGroup('def').set('relpermeability', {'1' '0' '0' '0' '1' '0' '0' '0' '1'});
    model.component('comp1').material('mat1').propertyGroup('def').set('relpermittivity', {'1' '0' '0' '0' '1' '0' '0' '0' '1'});
    model.component('comp1').material('mat1').propertyGroup('def').set('dynamicviscosity', 'eta(T)');
    model.component('comp1').material('mat1').propertyGroup('def').set('ratioofspecificheat', '1.4');
    model.component('comp1').material('mat1').propertyGroup('def').set('electricconductivity', {'0[S/m]' '0' '0' '0' '0[S/m]' '0' '0' '0' '0[S/m]'});
    model.component('comp1').material('mat1').propertyGroup('def').set('heatcapacity', 'Cp(T)');
    model.component('comp1').material('mat1').propertyGroup('def').set('density', 'rho(pA,T)');
    model.component('comp1').material('mat1').propertyGroup('def').set('thermalconductivity', {'k(T)' '0' '0' '0' 'k(T)' '0' '0' '0' 'k(T)'});
    model.component('comp1').material('mat1').propertyGroup('def').set('soundspeed', 'cs(T)');
    model.component('comp1').material('mat1').propertyGroup('def').addInput('temperature');
    model.component('comp1').material('mat1').propertyGroup('def').addInput('pressure');
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('n', '');
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('ki', '');
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('n', '');
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('ki', '');
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('n', '');
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('ki', '');
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('n', {'1' '0' '0' '0' '1' '0' '0' '0' '1'});
    model.component('comp1').material('mat1').propertyGroup('RefractiveIndex').set('ki', {'0' '0' '0' '0' '0' '0' '0' '0' '0'});
    model.component('comp1').material('mat1').propertyGroup('NonlinearModel').set('BA', '(def.gamma+1)/2');
    model.component('comp1').material('mat1').propertyGroup('idealGas').func('Cp').label('Piecewise 2');
    model.component('comp1').material('mat1').propertyGroup('idealGas').func('Cp').set('arg', 'T');
    model.component('comp1').material('mat1').propertyGroup('idealGas').func('Cp').set('pieces', {'200.0' '1600.0' '1047.63657-0.372589265*T^1+9.45304214E-4*T^2-6.02409443E-7*T^3+1.2858961E-10*T^4'});
    model.component('comp1').material('mat1').propertyGroup('idealGas').func('Cp').set('argunit', 'K');
    model.component('comp1').material('mat1').propertyGroup('idealGas').func('Cp').set('fununit', 'J/(kg*K)');
    model.component('comp1').material('mat1').propertyGroup('idealGas').set('Rs', 'R_const/Mn');
    model.component('comp1').material('mat1').propertyGroup('idealGas').set('heatcapacity', 'Cp(T)');
    model.component('comp1').material('mat1').propertyGroup('idealGas').set('ratioofspecificheat', '1.4');
    model.component('comp1').material('mat1').propertyGroup('idealGas').set('molarmass', '0.02897');
    model.component('comp1').material('mat1').propertyGroup('idealGas').addInput('temperature');
    model.component('comp1').material('mat1').propertyGroup('idealGas').addInput('pressure');
    model.component('comp1').material('mat1').materialType('nonSolid');
    model.component('comp1').material('mat2').label('Copper');
    model.component('comp1').material('mat2').set('family', 'copper');
    model.component('comp1').material('mat2').propertyGroup('def').set('relpermeability', {'1' '0' '0' '0' '1' '0' '0' '0' '1'});
    model.component('comp1').material('mat2').propertyGroup('def').set('electricconductivity', {'5.998e7[S/m]' '0' '0' '0' '5.998e7[S/m]' '0' '0' '0' '5.998e7[S/m]'});
    model.component('comp1').material('mat2').propertyGroup('def').set('thermalexpansioncoefficient', {'17e-6[1/K]' '0' '0' '0' '17e-6[1/K]' '0' '0' '0' '17e-6[1/K]'});
    model.component('comp1').material('mat2').propertyGroup('def').set('heatcapacity', '385[J/(kg*K)]');
    model.component('comp1').material('mat2').propertyGroup('def').set('relpermittivity', {'1' '0' '0' '0' '1' '0' '0' '0' '1'});
    model.component('comp1').material('mat2').propertyGroup('def').set('density', '8960[kg/m^3]');
    model.component('comp1').material('mat2').propertyGroup('def').set('thermalconductivity', {'400[W/(m*K)]' '0' '0' '0' '400[W/(m*K)]' '0' '0' '0' '400[W/(m*K)]'});
    model.component('comp1').material('mat2').propertyGroup('Enu').set('E', '');
    model.component('comp1').material('mat2').propertyGroup('Enu').set('nu', '');
    model.component('comp1').material('mat2').propertyGroup('Enu').set('E', '');
    model.component('comp1').material('mat2').propertyGroup('Enu').set('nu', '');
    model.component('comp1').material('mat2').propertyGroup('Enu').set('E', '');
    model.component('comp1').material('mat2').propertyGroup('Enu').set('nu', '');
    model.component('comp1').material('mat2').propertyGroup('Enu').set('E', '110e9[Pa]');
    model.component('comp1').material('mat2').propertyGroup('Enu').set('nu', '0.35');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('rho0', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('alpha', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('Tref', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('rho0', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('alpha', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('Tref', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('rho0', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('alpha', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('Tref', '');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('rho0', '1.72e-8[ohm*m]');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('alpha', '0.0039[1/K]');
    model.component('comp1').material('mat2').propertyGroup('linzRes').set('Tref', '298[K]');
    model.component('comp1').material('mat2').propertyGroup('linzRes').addInput('temperature');

    model.component('comp1').physics('mf').feature('scu1').set('Js0', {'0'; '1e3'; '0'});

    model.component('comp1').mesh('mesh1').feature('size').set('hauto', 1);
    model.component('comp1').mesh('mesh1').run;

    model.study.create('std1');
    model.study('std1').create('freq', 'Frequency');

    model.sol.create('sol1');
    model.sol('sol1').study('std1');
    model.sol('sol1').attach('std1');
    model.sol('sol1').create('st1', 'StudyStep');
    model.sol('sol1').create('v1', 'Variables');
    model.sol('sol1').create('s1', 'Stationary');
    model.sol('sol1').feature('s1').create('p1', 'Parametric');
    model.sol('sol1').feature('s1').create('fc1', 'FullyCoupled');
    model.sol('sol1').feature('s1').feature.remove('fcDef');

    model.sol('sol1').attach('std1');
    model.sol('sol1').feature('st1').label('Compile Equations: Frequency Domain');
    model.sol('sol1').feature('v1').label('Dependent Variables 1.1');
    model.sol('sol1').feature('v1').set('clistctrl', {'p1'});
    model.sol('sol1').feature('v1').set('cname', {'freq'});
    model.sol('sol1').feature('v1').set('clist', frequency);
    model.sol('sol1').feature('s1').label('Stationary Solver 1.1');
    model.sol('sol1').feature('s1').feature('dDef').label('Direct 1');
    model.sol('sol1').feature('s1').feature('aDef').label('Advanced 1');
    model.sol('sol1').feature('s1').feature('aDef').set('cachepattern', true);
    model.sol('sol1').feature('s1').feature('p1').label('Parametric 1.1');
    model.sol('sol1').feature('s1').feature('p1').set('pname', {'freq'});

    model.sol('sol1').feature('s1').feature('p1').set('plistarr', frequency);
    model.sol('sol1').feature('s1').feature('p1').set('punit', {'Hz'});
    model.sol('sol1').feature('s1').feature('p1').set('pcontinuationmode', 'no');
    model.sol('sol1').feature('s1').feature('p1').set('preusesol', 'auto');
    model.sol('sol1').feature('s1').feature('fc1').label('Fully Coupled 1.1');
    model.sol('sol1').runAll;
    
    %%
    x_min = 0;
    x_max = 0.16;
    y_min = -0.16;
    y_max = -0.02;
    
    figure
    mphgeom(model)
    hold on
    line([x_min x_max],[y_min y_min])
    line([x_min x_max],[y_max y_max])
    line([x_min x_min],[y_min y_max])
    line([x_max x_max],[y_min y_max])
    plot(RRR(1:4),RRR(5:8),'xr')
    title('Best shield shape')

    x_x = linspace(x_min,x_max,100);
    y_y = linspace(y_min,y_max,150);
    [xx,yy] = meshgrid(x_x,y_y);
    zz = [xx(:),yy(:)]';
    normB_field_Comsol = mphinterp(model,'mf.normB','coord',zz,'solnum',1);
    Mag_field = max(normB_field_Comsol);
    final_model = model;
end

