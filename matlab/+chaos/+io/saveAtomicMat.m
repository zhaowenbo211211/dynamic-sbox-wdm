function saveAtomicMat(path, name, value)
% Save a single variable to a MAT file atomically: write to a unique temp
% file in the target directory, then rename into place so a reader never
% observes a half-written file.
[folder, base, ~] = fileparts(path);
tmp = fullfile(folder, sprintf('.%s.tmp%d.mat', base, feature('getpid')));
S.(name) = value; %#ok<STRNU>
save(tmp, '-struct', 'S', '-v7');
[ok, msg] = movefile(tmp, path);
if ~ok
    if isfile(tmp), delete(tmp); end
    error('chaos:io:MoveFail', 'Cannot finalize %s: %s', path, msg);
end
end
