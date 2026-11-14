% Regenerate the 'S. Fig 4b' step-size columns of NIHMS1543378-supplement-source_data7.xlsx.
% MATLAB default stream (Mersenne Twister, seed 5489); runs in GNU Octave too.
% Skip the first 6804 rand draws, then for each force column in ascending force order and each
% 2-unit-wide bin [lo, lo+2) in ascending order draw as many values as the published column
% has in that bin and write lo + 2*rand.  Only the bin counts come from the published column.
csvfile = 'Nature-physics-2020-PMC8049612-10.1038--s41567-019-0757-4-dynein-step-sizes.csv';
if exist('OCTAVE_VERSION','builtin')
    rand('state', load('mt19937_seed5489_state.txt'));
else
    rng('default');
end
skip = 6804; width = 2; tol = 1e-13;

fid = fopen(csvfile); L = fgetl(fid); hdr = strsplit(L, ',', 'CollapseDelimiters', false);
D = zeros(0, numel(hdr)-2); 
while true
    L = fgetl(fid); if ~ischar(L), break; end
    f = strsplit(L, ',', 'CollapseDelimiters', false);
    if ~isempty(f{2}), continue; end            % 'mean' and 's.e.' rows
    D(end+1, :) = str2double(f(3:end));          %#ok<AGROW>
end
fclose(fid);
force = str2double(hdr(3:end));
[~, order] = sort(force);

rand(skip, 1);
nok = 0; nall = 0;
for k = order
    v = D(~isnan(D(:, k)), k);
    lo = width * floor(v / width);
    g = zeros(size(v)); i = 0;
    for b = unique(lo)'
        n = sum(lo == b);
        g(i+1:i+n) = b + width * rand(n, 1);
        i = i + n;
    end
    nok = nok + sum(abs(v - g) <= tol); nall = nall + numel(v);
end
fprintf('%d of %d values reproduced in MATLAB/Octave.\n', nok, nall);
