function lyap = benettinQR(stepFun, jacFun, x0, N)
% Benettin QR Lyapunov spectrum in log2 per iteration, sorted descending.
% stepFun: x_{n+1} = stepFun(x_n) for a column vector x.
% jacFun:  J = jacFun(x) square Jacobian at x.
x0 = x0(:);
dim = numel(x0);
x = x0;
Q = eye(dim);
logsum = zeros(dim, 1);
for n = 1:N
    J = jacFun(x);
    M = J * Q;
    [Q, R] = qr(M);
    d = abs(diag(R));
    d(d == 0) = realmin;
    logsum = logsum + log(d);
    x = stepFun(x);
end
lyap = sort(logsum / N / log(2), 'descend');
lyap = lyap(:);
end
