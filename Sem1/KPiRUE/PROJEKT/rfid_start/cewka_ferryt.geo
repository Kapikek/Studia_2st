// Uproszczony przekroj 2D. Jednostka: metr.
// Wymiary PRZYKLADOWE, nie sa geometria katalogowa modulu Grove.
SetFactory("OpenCASCADE");
airHalf = 0.08;
coreHalf = 0.015;
coreThickness = 0.003;
coilWidth = 0.003;
coilHeight = 0.004;
gap = 0.001;

Rectangle(1) = {-airHalf, -airHalf, 0, 2*airHalf, 2*airHalf};
Rectangle(2) = {-coreHalf, -coreThickness/2, 0, 2*coreHalf, coreThickness};
Rectangle(3) = {-coreHalf-gap-coilWidth, -coilHeight/2, 0, coilWidth, coilHeight};
Rectangle(4) = {coreHalf+gap, -coilHeight/2, 0, coilWidth, coilHeight};
air[] = BooleanDifference{ Surface{1}; Delete; }{ Surface{2,3,4}; };
Coherence;

Physical Surface("Powietrze", 1) = {air[]};
Physical Surface("Ferryt", 2) = {2};
Physical Surface("Cewka_plus", 3) = {3};
Physical Surface("Cewka_minus", 4) = {4};
eps = 1e-7;
bottom[] = Curve In BoundingBox{-airHalf-eps,-airHalf-eps,-eps,airHalf+eps,-airHalf+eps,eps};
top[] = Curve In BoundingBox{-airHalf-eps,airHalf-eps,-eps,airHalf+eps,airHalf+eps,eps};
left[] = Curve In BoundingBox{-airHalf-eps,-airHalf-eps,-eps,-airHalf+eps,airHalf+eps,eps};
right[] = Curve In BoundingBox{airHalf-eps,-airHalf-eps,-eps,airHalf+eps,airHalf+eps,eps};
Physical Curve("Granica_zewnetrzna", 10) = {bottom[],top[],left[],right[]};
Mesh.MeshSizeMin = 0.0003;
Mesh.MeshSizeMax = 0.005;
Mesh.MeshSizeFromCurvature = 12;
Mesh.MshFileVersion = 2.2;
