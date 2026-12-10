function seq = seq_Intertwining_logistic_k(miu,u,v,w,seq_length,k1)
%seq based on Intertwining_logistic map
%   

for i=1:1:1000
   [u,v,w] = Intertwining_logistic_k(miu,u,v,w,k1);
end

for i=1:1:seq_length
    
    [u,v,w] = Intertwining_logistic_k(miu,u,v,w,k1);
    seq(i) = u;
    
    
end




end

