function r = autocorrelation(sbox)
% Absolute indicator of each coordinate function: max_{w != 0} |C_i(w)|,
% where C_i(w) = sum_x (-1)^{f_i(x) xor f_i(x xor w)}. Lower is better; the
% AES S-box (n=8) has value 32 for every coordinate. For w != 0 only.
[L, n] = validateSbox(sbox); %#ok<ASGLU>
bits = truthTables(sbox);
x = (0:L-1).';
ac = zeros(1, n);
for i = 1:n
    g = double(bits(:, i));
    best = 0;
    for w = 1:L-1
        xw = bitxor(x, w);
        c = sum(g ~= g(xw + 1));           % #positions where f flips
        Cw = abs(L - 2*c);                 % |C_f(w)| = |#same - #diff|
        if Cw > best, best = Cw; end
    end
    ac(i) = best;
end
r = struct('values', ac, 'max', max(ac), 'mean', mean(ac));
end
