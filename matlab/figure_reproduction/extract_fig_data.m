%  extract_fig_data.m — batch-extract plotted data from legacy .fig files.
% Products: outputs/fig_data/<name>.mat (struct array of series) + summary txt.
% Read-only w.r.t. the .fig sources.
function extract_fig_data(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
outDir = fullfile(rootDir, 'outputs', 'fig_data');
if ~exist(outDir, 'dir'), mkdir(outDir); end

figs = { ...
    fullfile(rootDir, 'wolf_le', 'lyp_wolf2.fig'); ...
    fullfile(rootDir, 'scale_index', 'scale_cmp_4_64.fig'); ...
    fullfile(rootDir, 'scale_index', 'scale_index_modification_quantum_chaotic_map_4_64_bit.fig'); ...
    fullfile(rootDir, 'fuzzy_entropy', 'FE_approving_1.fig'); ...
    fullfile(rootDir, 'fuzzy_entropy', 'FE_approving_2.fig'); ...
    fullfile(rootDir, 'difference_distribution', 'at-diff_16bit_approving_255d.fig'); ...
    fullfile(rootDir, 'probability_density', 'prob_quatum_8bit.fig'); ...
    fullfile(rootDir, 'probability_density', 'prob_quatum_16bit.fig'); ...
    fullfile(rootDir, 'probability_density', 'prob_quatum_32bit.fig'); ...
    fullfile(rootDir, 'probability_density', 'prob_modifa_quatum_16bit.fig'); ...
    fullfile(rootDir, 'probability_density', 'prob_compare_8bit.fig'); ...
    };

fid = fopen(fullfile(outDir, 'summary.txt'), 'w');
for k = 1:numel(figs)
    f = figs{k};
    [~, name, ~] = fileparts(f);
    if ~exist(f, 'file')
        fprintf(fid, 'MISSING: %s\n', f);
        continue;
    end
    try
        hFig = openfig(f, 'new', 'invisible');
        series = struct('name', {}, 'x', {}, 'y', {}, 'type', {}, 'axes_label', {});
        axList = findall(hFig, 'Type', 'axes');
        for a = 1:numel(axList)
            ax = axList(a);
            try
                xlab = get(ax, 'XLabel'); ylab = get(ax, 'YLabel');
                xs = get(xlab, 'String'); ys = get(ylab, 'String');
                if iscell(xs), xs = xs{1}; end
                if iscell(ys), ys = ys{1}; end
                if ~ischar(xs), xs = char(string(xs)); end
                if ~ischar(ys), ys = char(string(ys)); end
                axlab = sprintf('x=%s | y=%s', xs, ys);
            catch
                axlab = '';
            end
            for typ = {'line', 'bar', 'stair', 'area', 'patch'}
                objs = findall(ax, 'Type', typ{1});
                for o = 1:numel(objs)
                    try
                        obj = objs(o);
                        if strcmp(typ{1}, 'patch') && ~isa(obj, 'matlab.graphics.chart.primitive.Area')
                            continue % skip legend/frame patches
                        end
                        xd = []; yd = [];
                        if isprop(obj, 'XData'), xd = get(obj, 'XData'); end
                        if isprop(obj, 'YData'), yd = get(obj, 'YData'); end
                        if isempty(yd), continue; end
                        nm = '';
                        if isprop(obj, 'DisplayName')
                            nm = get(obj, 'DisplayName');
                        end
                        if isempty(nm) && isprop(obj, 'Tag'), nm = get(obj, 'Tag'); end
                        s = struct('name', nm, 'x', double(xd(:).'), ...
                            'y', double(yd(:).'), 'type', typ{1}, 'axes_label', axlab);
                        series(end+1) = s; %#ok<AGROW>
                    catch
                        continue
                    end
                end
            end
        end
        save(fullfile(outDir, [name '.mat']), 'series', '-v7');
        fprintf(fid, 'OK: %s (%d series)\n', name, numel(series));
        for s = 1:numel(series)
            yy = series(s).y;
            if ~isempty(yy)
                fprintf(fid, '   [%s] "%s" n=%d y[min/mean/max]=%.6g/%.6g/%.6g x[min/max]=%.6g/%.6g\n', ...
                    series(s).type, series(s).name, numel(yy), ...
                    min(yy(~isnan(yy))), mean(yy(~isnan(yy))), max(yy(~isnan(yy))), ...
                    min(series(s).x), max(series(s).x));
            end
        end
        close(hFig);
    catch ME
        fprintf(fid, 'FAIL: %s -> %s\n', name, ME.message);
    end
end
fclose(fid);
fprintf('extract_fig_data done -> %s\n', outDir);
end
