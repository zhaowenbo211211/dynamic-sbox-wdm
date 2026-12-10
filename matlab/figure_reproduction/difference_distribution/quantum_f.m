function [x1,y1,z1] = quantum_f(x,y,z,r,ebeta,e2beta)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明




x1 = r*(x-x^2)-r*y;
y1 = -y*e2beta+ebeta*r*(2*y-2*x*z);
z1 = -z*e2beta+ebeta*r*(2*(1-x)*z-2*x*y-x);




end

