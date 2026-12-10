function [x1,y1,z1]=dis_liu(x,y,z)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明

S=0.0020;
a = 16;
b = 32;
c = 4;
h = 4;
k = 1;

x1 = S*a*(y-x)+x;
y1 = S*(b*x-k*x*z)+y;
z1 = -S*(c*z-h*x^2)+z;




end

