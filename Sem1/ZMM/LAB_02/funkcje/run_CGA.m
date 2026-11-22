clear
clc

VISI = 1; % Czy drukowac wyniki kolejnych iteracji 1 - Tak / 0 - Nie

%##########################################################################################
% UWAGA:
%##########################################################################################
%
%   Ze wzgledu na ograniczenia plot_function nalezy uzywac nastepujacych nazw
% 	minimalizowanych funkcji/plikow:
%
%    1. fsphere (funkcja sferyczna zdefiniowana w pliku fsphere.m)
%    2. fpeaks  (funkcja peaks zdefiniowana w pliku fpeaks.m)
%    3. frosen  (funkcja Rosenbrocka zdefiniowana w pliku frosen.m)
%    4. frastr  (funkcja Rastrigina zdefiniowana w pliku frastr.m)
%    5. fgoldpr  (funkcja Goldsteina-Price'a zdefiniowana w pliku fgoldpr.m)
%
%##########################################################################################
%

ff     = 'fsphere'; % Nazwa pliku gdzie zdefiniowana jest minimalizowana funkcja
                    % BEZ ROZSZERZENIA !!!

NoP    = 70;
x1_min = -3; % Minimalna wartosc x1
x1_max =  3; % Maksymalna wartosc x1
x2_min = -3; % Minimalna wartosc x2
x2_max =  3; % Maksymalna wartosc x2

cont = -10;  % Pozycja plaszczyzny z konturem
%
plot_function(ff,x1_min,x1_max,x2_min,x2_max,NoP,cont);

maxit     = 100;		   % Maksymalna liczba iteracji 
                           % (Kryterium zakonczenia dzialania algorytmu)
popsize   = 16;		       % Rozmiar populacji
mutrate   = 0.2;           % Wspolczynnik mutacji

CGA(VISI,ff,x1_min,x1_max,x2_min,x2_max,cont, maxit, popsize, mutrate);
