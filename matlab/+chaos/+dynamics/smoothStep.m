function out = smoothStep(state, r)
% Smooth (pre-mod) historical application map, identical to
% HistoricalApplicationMap.step except the three mod(.,1) wraps are omitted.
% State order is [x y z d] where d is the delayed z. Used for Jacobian checks.
validateattributes(state, {'double'}, {'real','finite','size',[1 4]});
x0 = state(1); y0 = state(2); z0 = state(3); zn0 = state(4);
k1 = 0.001953125; k2 = 0.000003814697265625; k = 64;
x = r*(x0 - x0^2 - r*y0) + zn0*k;
y = -y0*k2 + k1*r*((2 - 2*x0)*y0 - 2*x0*z0) + k*x;
z = -z0*k2 + k1*r*(2*(1 - x0)*z0 - 2*x0*y0 - x0) + k*y;
out = [x y z z0];
end
