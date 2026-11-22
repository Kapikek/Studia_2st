function [best_value , best_individual] = CGA(VISI,ff,x1_min,x1_max,x2_min,x2_max,cont,maxit, popsize, mutrate)


%%           Continuous Genetic Algorithm

%  minimizes the objective function designated in ff
%  Before beginning, set all the parameters in parts I, II, and III

%_____________________________________________________________
%                       I Setup the GA

npar = 2;                             % number of optimization variables
varlo_1 = x1_min; varhi_1 = x1_max;          % variable limits
varlo_2 = x2_min; varhi_2 = x2_max;          % variable limits

%_____________________________________________________________
%                       II Stopping criteria
% maxit=100;				% max number of iterations
mincost=-1e20;          % minimum cost

%_____________________________________________________________
%                       III GA parameters
% popsize = 4;		     % set population size
% mutrate = 0.3;         % set mutation rate
selection=0.5;           % fraction of population kept
Nt=npar;                 % continuous parameter GA Nt=#variables

keep=floor(selection*popsize);% #population members that survive
nmut=ceil((popsize-1)*Nt*mutrate);	% total number of mutations
M=ceil((popsize-keep)/2);		% number of matings

%_____________________________________________________________
%               Create the initial population
iga=0;	            % generation counter initialized
par(:,1)=(varhi_1-varlo_1)*rand(popsize,1)+varlo_1;  % random 
par(:,2)=(varhi_2-varlo_2)*rand(popsize,1)+varlo_2;  % random 

for zxc=1:length(par(:,1))
    cost(zxc)=feval(ff,par(zxc,:));% calculates population cost using ff
    hold on
    % draw first randomed population
    plot3(par(zxc,1),par(zxc,2),cost(zxc),...
    'ro',...
    'LineWidth',0.5,...
    'MarkerEdgeColor','k',...
    'MarkerFaceColor','r',...
    'MarkerSize',7)

    plot3(par(zxc,1),par(zxc,2),cont,...
    'ro',...
    'LineWidth',0.5,...
    'MarkerEdgeColor','k',...
    'MarkerFaceColor','r',...
    'MarkerSize',4)
end
% pause %wait for keypressed

[cost,ind]=sort(cost);        % min cost in element 1
par=par(ind,:);               % sort continuous 
minc(1)=min(cost);            % minc contains min of 
meanc(1)=mean(cost);          % meanc contains mean of population

%_____________________________________________________________
%               Iterate through generations

if VISI
    fprintf('Generation      Cost\n');
    fprintf('----------   -----------\n');
end
while iga<maxit
    iga=iga+1;               % increments generation counter
    %_____________________________________________________________
    %                       Pair and mate 
    M=ceil((popsize-keep)/2);		% number of matings
    prob=flipud([1:keep]'/sum([1:keep]));   % weights chromosomes
    odds=[0 cumsum(prob(1:keep))'];	% probability distribution function
    pick1=rand(1,M);			    		% mate #1
    pick2=rand(1,M);			    		% mate #2

    % ma and pa contain the indicies of the chromosomes that will mate
    ic=1;
    while ic<=M
        for id=2:keep+1
            if pick1(ic)<=odds(id) & pick1(ic)>odds(id-1)
                ma(ic)=id-1;
            end
            if pick2(ic)<=odds(id) & pick2(ic)>odds(id-1)
                pa(ic)=id-1;
            end
        end
        ic=ic+1;
    end

    %_____________________________________________________________
    %           Performs mating using single point crossover
    ix=1:2:keep;                        % index of mate #1
    xp=ceil(rand(1,M)*Nt);  	        % crossover point
    r=rand(1,M);                        % mixing parameter
    for ic=1:M
        xy=par(ma(ic),xp(ic))-par(pa(ic),xp(ic));  % ma and pa mate
        par(keep+ix(ic),:)=par(ma(ic),:);          % 1st offspring
        par(keep+ix(ic)+1,:)=par(pa(ic),:);        % 2nd offspring
        par(keep+ix(ic),xp(ic))=par(ma(ic),xp(ic))-r(ic).*xy; % 1st     
        par(keep+ix(ic)+1,xp(ic))=par(pa(ic),xp(ic))+r(ic).*xy; % 2nd
            if xp(ic)<npar % crossover when last variable not selected
                par(keep+ix(ic),:)=[par(keep+ix(ic),1:xp(ic)) par(keep+ix(ic)+1,xp(ic)+1:npar)];
                par(keep+ix(ic)+1,:)=[par(keep+ix(ic)+1,1:xp(ic)) par(keep+ix(ic),xp(ic)+1:npar)];
            end % if
    end

    %_____________________________________________________________
    %                       Mutate the population
    mrow=sort(ceil(rand(1,nmut)*(popsize-1))+1);
    mcol=ceil(rand(1,nmut)*Nt);
    for ii=1:nmut
        if mcol(ii)==1
            par(mrow(ii),mcol(ii))=(varhi_1-varlo_1)*rand+varlo_1;  % mutation
        else
            par(mrow(ii),mcol(ii))=(varhi_2-varlo_2)*rand+varlo_2;  % mutation
        end
    end % ii

    %_____________________________________________________________
    % The new offspring and mutated chromosomes are evaluated
    % cost=feval(ff,par);
    for zxc=1:length(par(:,1))
        cost(zxc)=feval(ff,par(zxc,:));% calculates population cost using ff
    end
    %_____________________________________________________________
    %           Sort the costs and associated parameters
    [cost,ind]=sort(cost);  
    par=par(ind,:);

    %_____________________________________________________________
    %           Do statistics for a single nonaveraging run
    minc(iga+1) = min(cost);
    meanc(iga+1) = mean(cost);
    
    %_____________________________________________________________
    %                       Stopping criteria
    if iga>maxit | cost(1)<mincost
        break
    end
    if VISI
        fprintf('%10d%14.5E\n', iga, cost(1));
    end
end %iga

if VISI
    fprintf('\n');
end

%_____________________________________________________________
%                      Displays the output

plot3(par(ind(1),1),par(ind(1),2),cost(1),...
    'go',...
    'LineWidth',0.5,...
    'MarkerEdgeColor','k',...
    'MarkerFaceColor','g',...
    'MarkerSize',7)
plot3(par(ind(1),1),par(ind(1),2),cont,...
     'go',...
     'LineWidth',0.5,...
     'MarkerEdgeColor','k',...
     'MarkerFaceColor','g',...
     'MarkerSize',4)
drawnow
hold off

pname = sprintf('%s_1',ff);
print(gcf,pname,'-dpng','-r600');

day=clock;
disp(datestr(datenum(day(1),day(2),day(3),day(4),day(5),day(6)),0))

fprintf('\nContinuous Genetic Algorithm\n')
fprintf('\nOptimized function is : %s\n', ff);

fprintf('\nNumber of parameters  = %d\n', npar);
fprintf('Population size       = %d\n', popsize);
fprintf('Mutation rate         = %.3f\n', mutrate);
fprintf('Number of generations = %d\n', iga);
fprintf('Best cost function    = %.5E\n', cost(1));

fprintf('\nBest solution : ');
fprintf('  %f',par(1,:));
fprintf('\n');

figure

iters=0:length(minc)-1;

plot(iters,minc,iters,meanc,'--');

legend('Best','P-average', 'Location', 'best');

xlabel('Generation');
ylabel('Value of cost function');

pname = sprintf('%s_2',ff);
print(gcf,pname,'-dpng','-r600');

best_value = cost(1);
best_individual= par(1,:);

return
end

% function plot_function(ff,x1_min,x1_max,x2_min,x2_max,NoP,cont)

% x1 = linspace (x1_min,x1_max,NoP);
% x2 = linspace (x2_min,x2_max,NoP);

% [x1,x2] = meshgrid(x1,x2);

% X(:,:,1) = x1;
% X(:,:,2) = x2;

% F1 = feval(ff,X);

% hold on
% xlabel('x_1')
% ylabel('x_2')
% zlabel('Function value')
% if strcmp(ff,'goldpr')
    % surf(x1,x2,F1);
% else
    % handles = surfc(x1,x2,F1);
    % hContour = handles(2); % get the handle to the contour lines
    % hContour.ContourZLevel = cont; % set the contour's Z position (default: hAxes.ZLim(1)=-10)
    % if strcmp(ff, 'rosen')
        % hContour.LevelStep = 50;
    % else
        % hContour.LevelStep = 0.5;
    % end
    % % We can also customize other aspects of the contour lines, for example:
    % hContour.LineWidth = 1; % set the contour lines' width (default: 0.5)
% end
% colorbar
% shading interp
% camlight
% light
% lighting phong
% rotate3d
% view(36,30)
% alpha(0.95)
% drawnow

% return
% end
