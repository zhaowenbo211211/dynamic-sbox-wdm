function r = bicSacMatrix(sbox)
% BIC-SAC: for each output bit pair i < j, the SAC of the Boolean function
% f_i xor f_j averaged over the n input bit positions. The matrix is
% symmetric with a zero diagonal; mean is over off-diagonal entries only.
[L, n] = validateSbox(sbox); %#ok<ASGLU>
bits = truthTables(sbox);
x = (0:L-1).';
M = zeros(n, n);
for i = 1:n
    for j = i+1:n
        g = mod(bits(:,i) + bits(:,j), 2);
        s = 0;
        for k = 1:n
            xk = bitxor(x, 2^(k-1));
            gk = mod(bits(xk+1,i) + bits(xk+1,j), 2);
            s = s + sum(g ~= gk);
        end
        v = s / (L*n);
        M(i,j) = v;
        M(j,i) = v;
    end
end
off = M(triu(true(n), 1));
r = struct('matrix', M, 'mean', mean(off));
end
