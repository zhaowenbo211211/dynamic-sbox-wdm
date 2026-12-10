function writeAtomic(path, content)
% Write text to a temp file in the same directory, then rename into place.
[folder, name, ext] = fileparts(path);
tmp = fullfile(folder, sprintf('.%s%s.tmp%d', name, ext, feature('getpid')));
fid = fopen(tmp, 'w', 'n', 'UTF-8');
if fid < 0
    error('chaos:io:WriteFail', 'Cannot create temp file in %s', folder);
end
try
    fprintf(fid, '%s', content);
    fclose(fid);
catch err
    fclose(fid);
    if isfile(tmp), delete(tmp); end
    rethrow(err);
end
[ok, msg] = movefile(tmp, path);
if ~ok
    if isfile(tmp), delete(tmp); end
    error('chaos:io:MoveFail', 'Cannot finalize %s: %s', path, msg);
end
end
