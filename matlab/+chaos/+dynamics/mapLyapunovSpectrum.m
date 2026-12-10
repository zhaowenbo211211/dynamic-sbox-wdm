function lyap = mapLyapunovSpectrum(r, initial, transient, iterations)
% Full 4D QR Lyapunov spectrum (log2 per iteration) of the continuous
% historical application map. Covers the complete delayed state [x y z d].
m = chaos.core.HistoricalApplicationMap(r);
step = @(s) m.step(s(:)')';        % column in -> column out
jac  = @(s) chaos.dynamics.smoothJacobian(s(:)', r); % 4x4 at column s
x = [initial(:); 0]; % full 4D state [x y z zDelay], delay initialized to 0
for i = 1:transient
    x = step(x);
end
lyap = chaos.dynamics.benettinQR(step, jac, x, iterations);
end
