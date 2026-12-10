function output_k = step_generator(bits_length,low_length,init_array,init_statue)
%UNTITLED2 此处显示有关此函数的摘要
%   此处显示详细说明

%low_length : finite precision
persistent x0;
persistent tx0;
persistent tx1;
persistent org_parameters;

persistent x01;
persistent tx01;
persistent tx11;
persistent org_parameters1;

persistent p;
if (init_statue==1)
    x0 = init_array(1);
    tx0 = init_array(2);
    tx1 = init_array(3);
    org_parameters = init_array;
    
    x01 = init_array(1);
    tx01 = x01;
    tx11 = init_array(3);
    org_parameters1(1)=x01;
    org_parameters1(2)=tx01;
    org_parameters1(3)=tx11;
    
    if(low_length>32)
        p=2^32-1;
    else
        p = 2^low_length-1;
    end
    while(isprime(p)==0)
      p=p-2;
    end
end



temp = 2*x0*tx1-tx0;
temp = mod(temp,p);

tx0 = tx1;
tx1 = temp;

temp = mod(temp,bits_length);
if(temp == 0)
    temp = 1;
end

output_k = temp;


if( tx0 == org_parameters(2) && tx1==org_parameters(3))
  
  temp1 = 2*x01*tx11-tx01;
  temp1 = mod(temp1,p);
  tx01 = tx11;
  tx11 = temp1;
    
    
  x0 = x0+1+temp+temp1;
  x0 = mod(x0,p);
  if(x0 == 0)
      x0 = 1;
  end
  tx1=2*x0;
  tx1 = mod(tx1,p);
  org_parameters(1) = x0;
  org_parameters(3) = tx1;
  
  if(tx01 == org_parameters1(2) && tx11 == org_parameters1(3))
    x01  = x01 + 1 + tx1;
    x01 = mod(x01,p);
    tx11 = 2*x01*tx11-tx01;
    tx11 = mod(tx11,p);
    
    org_parameters1(1) = x01;
    org_parameters1(3) = tx11;
    
      
      
      
  end
  
  
  
end



end

