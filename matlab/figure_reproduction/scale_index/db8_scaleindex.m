function [scale_index,ok,Ss,Tt,scal]= db8_scaleindex(inputseq,s0,s1,s_max)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明
wavename='db8';
     del_t = 0.05;
     %del_t = 1;
     s2=2*s1;
    if(s_max < s2)
        s_max = s2+1;
    end
    slength = s_max*1; %length = 1;
    nodes_l = 1/del_t;   % del_t = 0.05
    del_s = del_t; % del_s = del_t;
    b_a = floor(length(inputseq)/nodes_l);%b-a: 
    ok=1;
    if(b_a < 5*slength )
        ok=-1;
        scale_index=-1;
      
        
    end
    
     scal_start = 2*del_s;
    scal = scal_start:del_s:s_max;
    temp_t = 0;
    for i=1:1:length(inputseq)
        Tt(i) = temp_t;
        temp_t = temp_t + del_t;
    end
    
    coefs=cwt(inputseq,scal,wavename);
    
    n_scal =length(coefs(:,1));
    s_nor = sqrt(s_max);
    for i = 1:1:n_scal
        temp =sum(abs(coefs(i,:)));
        Ss(i) = temp/s_nor;
    end
    s1_i = floor(s1/del_s);
    s0_i = floor(s0/del_s);
    s2_i = floor(s2/del_s);
    
    S_max = Ss(s0_i);
    S_max_i = s0_i;
    for i = s0_i:1:s1_i
        if(Ss(i) > S_max)
            S_max = Ss(i);
            S_max_i = i;
            
        end
        
        
        
    end
   
    S_min = Ss(S_max_i+1);
    S_min_i = S_max_i+1;
    
    for i = S_min_i:1:s2_i
        if(Ss(i) < S_min)
            S_min = Ss(i);
            S_min_i = i;
            
        end 
       
        
    end
    
    if(S_min >= S_max)
        for i = S_min_i:1:length(Ss)
          if(Ss(i) > S_max)
            S_max = Ss(i);
            
          end 
        end
       
        
    end
        
        
        
        
        
        
    
    
    
    
    
    
    
    
    

    if (S_min == 0)
        scale_index = 0;
    else
        if(S_min < S_max)
          scale_index = S_min/S_max;
        else
          scale_index = S_max/S_min;
        end
    end
end

