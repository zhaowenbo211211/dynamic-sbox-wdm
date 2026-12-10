function r = vectorNonlinearity(sbox)
% Vectorial nonlinearity: the minimum nonlinearity over all 2^n - 1 nonzero
% linear combinations of the coordinate functions. This is the standard
% "nonlinearity of an S-box". For n=8 the AES S-box reaches 112.
[L, n] = validateSbox(sbox); %#ok<ASGLU>
bits = truthTables(sbox);
nl = zeros(1, L-1);
for v = 1:L-1
    mask = dec2bin(v, n).' - '0';          % MSB-first, matches truthTables
    par = mod(bits * mask, 2);             % parity of AND(v, S(x))
    g = 1 - 2*double(par);
    W = fht(g);
    nl(v) = 2^(n-1) - 0.5*max(abs(W));
end
r = struct('min', min(nl), 'max', max(nl), 'mean', mean(nl));
end
