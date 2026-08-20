# Frontend App Structure

This folder contains the product application for Tipeshwar Living Forest Twin.

- `App.tsx` owns app state, routing between Home/Auth/Dashboard/Living Map, and API orchestration.
- `styles.css` contains the current product visual system.

The next frontend refactor should split `App.tsx` into:

- `pages/HomePage.tsx`
- `pages/AuthPage.tsx`
- `pages/DashboardPage.tsx`
- `pages/LivingMapPage.tsx`
- `components/map/TipeshwarLiveMap.tsx`
- `components/camera/CameraWorkbench.tsx`
- `lib/api.ts`
- `lib/exports.ts`
- `domain/forestTwin.ts`

The current move already keeps `src/main.tsx` as a clean React bootstrap instead of mixing bootstrapping with product logic.
