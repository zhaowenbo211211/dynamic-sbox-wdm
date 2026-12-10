function [x,y,z,zn1] = modifa_quantum_chaotic_map(x0,y0,z0,zn0,r)
%UNTITLED3 此处显示有关此函数的摘要
%   此处显示详细说明

k1 = 0.001953125;
k2 = 0.000003814697265625;


k = 2^6;
x = r*(x0-x0^2-r*y0)+zn0*k;
x = mod(x,1);
y = -y0*k2+k1*r*((2-2*x0)*y0-2*x0*z0)+k*x;
y = mod(y,1);
z = -z0*k2+k1*r*(2*(1-x0)*z0-2*x0*y0-x0)+k*y;
z = mod(z,1);

zn1 = z0;



end

