function [out_u,out_v,out_w]  = simple_Intertwining_logistic(miu,u,v,w)
%Intertwining logistic map

k1 = 64;
k2 = k1;
k3 = k1;

out_u = miu*k1*v*(1-u)+w;
out_u = mod(out_u,1);

out_v = miu*k2*v+w*(1+out_u^2);
out_v = mod(out_v,1);

out_w = miu*(out_u+out_v+k3)*(w-1/6*w^3);
out_w = mod(out_w,1);







end

