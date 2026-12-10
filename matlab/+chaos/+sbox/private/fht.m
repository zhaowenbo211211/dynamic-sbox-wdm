function y = fht(x)
% Fast Walsh-Hadamard transform (unnormalized, Sylvester/natural ordering).
% For a length-2^n input g with g(x+1) = (-1)^{f(x)}, the result y satisfies
% y(w+1) = sum_x (-1)^{f(x)} (-1)^{<w,x>} = the Walsh spectrum W_f(w).
x = x(:);
N = numel(x);
if N == 0 || N ~= 2^round(log2(N))
    error('chaos:sbox:Length', 'length must be a power of two.');
end
y = double(x);
h = 1;
while h < N
    for i = 1:2*h:N
        for j = i:i+h-1
            a = y(j);
            b = y(j+h);
            y(j) = a + b;
            y(j+h) = a - b;
        end
    end
    h = 2*h;
end
end
