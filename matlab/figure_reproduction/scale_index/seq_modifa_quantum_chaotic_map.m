function Seq = seq_modifa_quantum_chaotic_map(x,y,z,r,bits_length,seq_length)
%UNTITLED3 此处显示有关此函数的摘要
%   此处显示详细说明
zn1=0;
r = digital_on_device_with_finite_precision(r,bits_length);

x = digital_on_device_with_finite_precision(x,bits_length);
y = digital_on_device_with_finite_precision(y,bits_length);
z = digital_on_device_with_finite_precision(z,bits_length);
zn1 = digital_on_device_with_finite_precision(zn1,bits_length);

for i=1:1:1000
    [x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
    x = digital_on_device_with_finite_precision(x,bits_length);
    y = digital_on_device_with_finite_precision(y,bits_length);
    z = digital_on_device_with_finite_precision(z,bits_length);
    zn1 = digital_on_device_with_finite_precision(zn1,bits_length);
    
end

for i=1:1:seq_length
    [x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
    x = digital_on_device_with_finite_precision(x,bits_length);
    y = digital_on_device_with_finite_precision(y,bits_length);
    z = digital_on_device_with_finite_precision(z,bits_length);
    zn1 = digital_on_device_with_finite_precision(zn1,bits_length);
    
    Seq{1}(i) = x;
    Seq{2}(i) = y;
    Seq{3}(i) = z;
end








end

