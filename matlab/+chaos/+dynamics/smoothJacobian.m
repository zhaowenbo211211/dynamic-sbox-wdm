function J = smoothJacobian(state, r)
% Analytic Jacobian of the smooth (pre-mod) historical application map.
% State order [x y z d]. d/d of mod(.,1) is 1 almost everywhere, so this is
% the Jacobian of the continuous map used for the Lyapunov spectrum.
validateattributes(state, {'double'}, {'real','finite','size',[1 4]});
x = state(1); y = state(2); z = state(3);
k1 = 0.001953125; k2 = 0.000003814697265625; k = 64;
J = zeros(4, 4);
% A = x1 = r*(x - x^2 - r*y) + k*d
J(1,1) = r*(1 - 2*x);
J(1,2) = -r^2;
J(1,4) = k;
% B = y1 = -k2*y + k1*r*((2-2x)*y - 2*x*z) + k*x1
J(2,1) = k1*r*(-2*y - 2*z) + k*J(1,1);
J(2,2) = -k2 + k1*r*(2 - 2*x) + k*J(1,2);
J(2,3) = k1*r*(-2*x);
J(2,4) = k*J(1,4);
% C = z1 = -k2*z + k1*r*(2*(1-x)*z - 2*x*y - x) + k*y1
J(3,1) = k1*r*(-2*z - 2*y - 1) + k*J(2,1);
J(3,2) = k1*r*(-2*x) + k*J(2,2);
J(3,3) = -k2 + k1*r*(2*(1 - x)) + k*J(2,3);
J(3,4) = k*J(2,4);
% D = d1 = z
J(4,3) = 1;
end
