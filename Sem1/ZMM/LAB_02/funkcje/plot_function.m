function plot_function(ff,x1_min,x1_max,x2_min,x2_max,NoP,cont)

figure

x1 = linspace (x1_min,x1_max,NoP);
x2 = linspace (x2_min,x2_max,NoP);

[x1,x2] = meshgrid(x1,x2);

X(:,:,1) = x1;
X(:,:,2) = x2;

F1 = feval(ff,X);

hold on

xlabel('x_1')
ylabel('x_2')
zlabel('Function value')
if strcmp(ff,'fgoldpr')
    surf(x1,x2,F1);
else
    handles = surfc(x1,x2,F1);
    hContour = handles(2); % get the handle to the contour lines
    hContour.ContourZLevel = cont; % set the contour's Z position (default: hAxes.ZLim(1)=-10)
    if strcmp(ff, 'frosen')
        hContour.LevelStep = 50;
    else
        hContour.LevelStep = 0.5;
    end
    % We can also customize other aspects of the contour lines, for example:
    hContour.LineWidth = 1; % set the contour lines' width (default: 0.5)
end

colorbar
shading interp
camlight
light
lighting phong
rotate3d
view(36,30)
alpha(0.95)
drawnow

return
end
