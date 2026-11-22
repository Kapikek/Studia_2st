function [BEST_shape, Highest_shielding_factor_S] = GAcontinuous(maxit, popsize, frequency, Mag_field_without_shield)

diary on
%           Continuous Genetic Algorithm
%
%  minimizes the objective function designated in ff
%  Before beginning, set all the parameters in parts I, II, and III

%  Haupt & Haupt
%  2003

%_____________________________________________________________
%                       I Setup the GA
ff='Electromagnetic_shield_function';         % objective function
npar=8;                                 % number of optimization variables
varlo_1 = 0.13; varhi_1 = 0.18;          % variable limits
varlo_2 = 0.13; varhi_2 = 0.18;          % variable limits
varlo_3 = 0.13; varhi_3 = 0.18;
varlo_4 = 0.13; varhi_4 = 0.18;

varlo_5 = -0.03; varhi_5 = 0.03;          % variable limits
varlo_6 = -0.06; varhi_6 = 0.0;          % variable limits
varlo_7 = -0.09; varhi_7 = -0.03;
varlo_8 = -0.12; varhi_8 = -0.06;

%_____________________________________________________________
%                       II Stopping criteria
% maxit = 5;				% max number of iterations
mincost = 0;              % minimum cost

%_____________________________________________________________
%                       III GA parameters
%popsize = 10;		     % set population size
mutrate = 0.2;%.2;	 % set mutation rate
selection = 0.5;	     % fraction of population kept
Nt=npar;               % continuous parameter GA Nt=#variables

keep=floor(selection*popsize);% #population members that survive
nmut=ceil((popsize-1)*Nt*mutrate);	% total number of mutations
M=ceil((popsize-keep)/2);		% number of matings

%_____________________________________________________________
%               Create the initial population
iga=0;	            % generation counter initialized
par(:,1)=(varhi_1-varlo_1)*rand(popsize,1)+varlo_1;  % random 
par(:,2)=(varhi_2-varlo_2)*rand(popsize,1)+varlo_2;  % random 
par(:,3)=(varhi_3-varlo_3)*rand(popsize,1)+varlo_3;  % random
par(:,4)=(varhi_4-varlo_4)*rand(popsize,1)+varlo_4;  % random 

par(:,5)=(varhi_5-varlo_5)*rand(popsize,1)+varlo_5;  % random 
par(:,6)=(varhi_6-varlo_6)*rand(popsize,1)+varlo_6;  % random 
par(:,7)=(varhi_7-varlo_7)*rand(popsize,1)+varlo_7;  % random
par(:,8)=(varhi_8-varlo_8)*rand(popsize,1)+varlo_8;  % random 

for zxc=1:length(par(:,1))
    cost(zxc)=feval(ff,par(zxc,:),frequency);% calculates population cost using ff
end
[cost,ind]=sort(cost);        % min cost in element 1
par=par(ind,:);               % sort continuous 
minc(1)=min(cost);            % minc contains min of 
meanc(1)=mean(cost);          % meanc contains mean of population

%_____________________________________________________________
%               Iterate through generations
while iga<maxit
   iga=iga+1;               % increments generation counter
   %plot(iga,(Mag_field_without_shield - minc(iga))/Mag_field_without_shield*100,'-.','Markersize',12);
   plot(iga,minc(iga),'-x','Markersize',12);
   xlabel('Generations')
   ylabel('Magnetic field in protected region (A/m)')
   grid on
   iga
   cost(1)
   hold on
   drawnow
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
    elseif mcol(ii)==2
        par(mrow(ii),mcol(ii))=(varhi_2-varlo_2)*rand+varlo_2;  % mutation
    elseif mcol(ii)==3
        par(mrow(ii),mcol(ii))=(varhi_3-varlo_3)*rand+varlo_3;  % mutation
    elseif mcol(ii)==4
        par(mrow(ii),mcol(ii))=(varhi_4-varlo_4)*rand+varlo_4;  % mutation
    elseif mcol(ii)==5
        par(mrow(ii),mcol(ii))=(varhi_5-varlo_5)*rand+varlo_5;  % mutation
    elseif mcol(ii)==6
        par(mrow(ii),mcol(ii))=(varhi_6-varlo_6)*rand+varlo_6;  % mutation
    elseif mcol(ii)==7
        par(mrow(ii),mcol(ii))=(varhi_7-varlo_7)*rand+varlo_7;  % mutation
    else
        par(mrow(ii),mcol(ii))=(varhi_8-varlo_8)*rand+varlo_8;  % mutation
    end
end % ii

%_____________________________________________________________
%   The new offspring and mutated chromosomes are evaluated
%cost=feval(ff,par);
for zxc=1:length(par(:,1))
    cost(zxc)=feval(ff,par(zxc,:),frequency);% calculates population cost using ff
end
%_____________________________________________________________
%           Sort the costs and associated parameters
[cost,ind]=sort(cost);  
par=par(ind,:);

%_____________________________________________________________
%           Do statistics for a single nonaveraging run
   minc(iga+1)=min(cost);
   meanc(iga+1)=mean(cost);

%_____________________________________________________________
%                       Stopping criteria
if iga>maxit | cost(1)<mincost
   break
end

[iga cost(1)]

end %iga
%_____________________________________________________________
%                      Displays the output
day=clock;
disp(datestr(datenum(day(1),day(2),day(3),day(4),day(5),day(6)),0))
disp(['optimized function is ' ff])
format short g
disp(['popsize = ' num2str(popsize) ' mutrate = ' num2str(mutrate) ' # par = ' num2str(npar)])
disp(['#generations=' num2str(iga) ' best cost=' num2str(cost(1))])
disp(['best solution'])
Highest_shielding_factor_S = (Mag_field_without_shield - cost(1))/Mag_field_without_shield*100;
disp([num2str(par(1,:))])
disp('continuous genetic algorithm')
figure
iters=0:length(minc)-1;
plot(iters,(Mag_field_without_shield - minc)/Mag_field_without_shield*100,'Linewidth',2);
xlabel('generation');
ylabel('Shieldong factor S(%)');
grid on

save work_AG_cont
diary off

BEST_shape = (par(1,:));