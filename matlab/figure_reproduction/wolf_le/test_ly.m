
clear;
clc;
N=5000;
seq_length=N;

x = 0.1512112145;
y = 0.4012213121;
z = 0.9012331921;

t=1;
m = 10;
fs = 2;
tic;                                % tic;与toc;配合使用能够返回程序运行时间
bar = waitbar(0,'准备计算...'); 
rend = 4;
total_points = 500;
inter = rend/total_points;
for r=0.001:inter:rend
    Seq = seq_modifa_quantum_chaotic_map(x,y,z,r,seq_length);
    
    
    
    for k=1:1:3
        data=Seq{k}';
       [autocor,lags] = xcorr(data,'coeff');
      [pksh,lcsh] = findpeaks(autocor);
      short = mean(diff(lcsh))/2;
   
        [pklg,lclg] = findpeaks(autocor, ...
           'MinPeakDistance',ceil(short)*fs,'MinPeakheight',0.3);
         long = mean(diff(lclg))/fs;
         P =floor( long);
   
         tau=P;
         lambda_1=lyapunov_wolf(data,N,m,tau,P);
         all_lam{k}(t) = lambda_1;
         bb{k}(t) =r;
         
    
    end
    str=['计算中...',num2str(100*r/rend),'%'];    % 百分比形式显示处理进程,不需要删掉这行代码就行
    waitbar(r/rend,bar,str)   
    t = t+1;
    
    
    
    
       
end
toc;


plot(bb{1},all_lam{1},'r');
hold on;
plot(bb{2},all_lam{2},'g');
hold on;
plot(bb{3},all_lam{3},'b');
axis([0,rend,0,1]);
yl = ylabel('$Lyapunov \quad exponent$');
xl = xlabel('$r$');
leg=legend('$x$','$y$','$z$');
set(xl,'interpreter','latex');
set(yl,'interpreter','latex');
set(leg,'interpreter','latex');
