Hidden-tab review (Team Dev D)
- DRY v2 data n=20: hidden-any n=17 chain(getQueueCount-pick) median 3537ms (2696-7167); visible n=3 median 2968 (2765-3328). pick median hidden 1672 vs visible 996 (+~700ms = 1s timer clamp). lagMaxMs: hidden 750-860 (=1000ms clamp of 250ms interval), visible 2-5. No intensive throttling (would be ~60s lag).
- Chain spread similar in visible earlier rounds (3.5-8s) => server variance dominates; n too thin for causal claim.
- Sources: developer.chrome.com/blog/timer-throttling-in-chrome-88 ; /blog/background_tabs ; /blog/freezing-on-energy-saver
