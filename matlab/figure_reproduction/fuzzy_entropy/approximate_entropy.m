function apee = approximate_entropy(seq,k,m0)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明
allc=0;
n = length(seq);
for i=1:1:n
    
    allc = allc + seq(i);
    
end

miu = allc/n;

allc = 0;
for i = 1:1:n
     allc = allc+ (seq(i)-miu)^2;
    
end

tau = sqrt(allc/n); % 

r = k*tau;



for m = m0:1:(m0+1)

for i=1:1:(n-m+1)
   for j=1:1:m
       xx(i,j) =seq(i-1+j);
   end
end

for i=1:1:(n-m+1)
     c(i)=0;

     for j=1:1:(n-m+1)
        dd = 0;

         for ti=1:1:m
                   
                     dtemp=abs(xx(i,ti)-xx(j,ti));
                     if(dtemp > dd)
                         dd = dtemp;
                     end
                   
         end

         if(dd < r)
            c(i) = c(i)+1;
         end
         
     end
     c(i) = c(i)/(n-m+1);

end

ae = 0;

for i = 1:1:(n-m+1)
    
    if(c(i) > 0)
      ae = ae+ log(c(i));
    end
end

    ae = ae/(n-m+1);
    ape(m-m0+1) = ae;
end

apee=ape(1)-ape(2);





end

