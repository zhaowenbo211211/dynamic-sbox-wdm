function seq = seq_simple_Intertwining_logistic(miu,u,v,w,seq_length)
%seq based on Intertwining_logistic map
%   

for i=1:1:1000
   [u,v,w] = simple_Intertwining_logistic(miu,u,v,w);
end

for i=1:1:seq_length
    
    [u,v,w] = simple_Intertwining_logistic(miu,u,v,w);
    seq(i) = u;
    
    
end




end

