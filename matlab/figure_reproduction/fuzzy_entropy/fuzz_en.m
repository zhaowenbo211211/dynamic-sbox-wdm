function fuzzen = fuzz_en(data,m,k)
%UNTITLED15 此处显示有关此函数的摘要
%   此处显示详细说明 r = k*std ,k = 0.2;

r = std(data,0)*k;
n = length(data);

for i=1:1:n-m+1
    u0 = 0;
    for j=0:1:m-1
        u0 = u0 + data(i+j);
        
    end
    
    u0 = u0/m;
    for j=0:1:m-1
        temp(j+1) = data(i+j)-u0;
        
    end
    xx{i} = temp;
    
    clear temp;
    
end

for i=1:1:n-m+1
    for j=1:1:n-m+1
       dist = fuzz_dist(xx{i},xx{j},m);
       A(i,j) = fuzz_A(dist,r);
    
    
    end
end 
    
for i=1:1:n-m+1
    temp_c = 0;
    
    for j=1:1:n-m+1
      temp_c = temp_c + A(i,j);
    
    end
      temp_c = temp_c - A(i,i);
    C(i) = temp_c/(n-m);
    
    
    
end
    
fuzzen = 0;


for i=1:1:n-m+1
    
    fuzzen = fuzzen + C(i);
    
end

fuzzen = fuzzen/(n-m+1);
fuzzen = log(fuzzen);






    
    
    
    
    





end

