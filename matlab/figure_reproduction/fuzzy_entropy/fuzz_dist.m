function dist = fuzz_dist(xx,yy,m)
%   计算切比雪夫距离
%   
for p=1:1:m
    
    temp_dist(p) = abs(xx(p) - yy(p));
        
end
dist = max(temp_dist);


end

