clear;
clc;
x = 0.135234552345235532456546645;
y = 0.240452544444784545252235555;
z = 0.530224454366456465363445245;

seq_length = 1000000;

t_start = 0.0;
t_end = 1.0;

len = 127;
bit_length = 8;
t = 1;

for r=0.1:0.11:0.99
  Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,bit_length,seq_length,1);
  seq = Seq{1};

  [xx,seq_prob_inter{t},seq_prob_list{t}] = prob_dis(seq,t_start,t_end,len);
  ls{t}=sprintf('$r= %0.2f$',r);
  t = t+1;
  clear Seq;
  clear seq;
end

figure(1);

for t=1:1:length(ls)
    
 plot(xx,seq_prob_inter{t});
 hold on;

end
 le = legend(ls);
 set(le,'Interpreter','Latex');
 xl = xlabel('$d$');
 yl = ylabel('$P$'); 
 set(xl,'Interpreter','Latex');
 set(yl,'Interpreter','Latex');


len = 255;
bit_length = 16;
t = 1;

for r=0.1:0.11:0.99
  Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,bit_length,seq_length,1);
  seq = Seq{1};

  [xx,seq_prob_inter{t},seq_prob_list{t}] = prob_dis(seq,t_start,t_end,len);
  ls{t}=sprintf('$r= %0.2f$',r);
  t = t+1;
  clear Seq;
  clear seq;
end

figure(2);

for t=1:1:length(ls)
    
 plot(xx,seq_prob_inter{t});
 hold on;

end
 le = legend(ls);
 set(le,'Interpreter','Latex');
 xl = xlabel('$d$');
 yl = ylabel('$P$'); 
 set(xl,'Interpreter','Latex');
 set(yl,'Interpreter','Latex');
 
 
 
 
 