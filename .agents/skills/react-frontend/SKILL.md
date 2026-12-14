---
name: react-frontend
description: Implements React UI with the app's existing framework, local state, and tests. Use when the task touches React, JSX, TSX, hooks, Vite, Next.js, or frontend components.
disable-model-invocation: true
---

# React

## Practices

Read these with this skill on every change. They are not optional:

- `.agents/skills/testing-strategy/SKILL.md`: the test-first workflow (red, green, refactor), the test portfolio, and test doubles.
- `.agents/skills/clean-code/SKILL.md`: SOLID, the dependency rule, and the smells that block the gate.
- `.agents/skills/engineering-principles/SKILL.md`: the Design, Testing, and Collaboration principles every change holds. Record a resolved tension as `Principle: <ID> over <ID> — <why>`.
- `.agents/skills/design-patterns/SKILL.md`: you decide which pattern, if any, fits the force in front of you.
- `.agents/skills/twelve-factor/SKILL.md`: when you touch runtime configuration, environment variables, or the build.
- Follow the `Style` and `Patterns` lines of the architecture decision; read `.agents/skills/architecture-patterns/CATALOG.md` for the pattern it names.
- When the change touches a trust boundary, apply `.agents/skills/cybersecurity/OWASP_TOP10_2025.md` for the categories involved.

## Before editing

1. Read `package.json`, the lockfile, and `stacks/react/AGENTS.template.md`.
2. Follow the framework already chosen (Vite, Next.js, or another). Do not introduce a second one.
3. Keep TypeScript when `tsconfig.json` exists. Do not convert a JavaScript app unless the user asks.
4. Query Context7 for the major version of React, the router, and the data library already in the repo.

## Components

- Function components and hooks.
- A component file owns its view. Put shared behavior in a hook when a second component needs it.
- Props that are required are required in the type. Do not default a required id to an empty string.
- Give every input an accessible name. Use a button for actions and a link for navigation.

## State

- Server state uses the client cache already in `package.json` (React Query, SWR, Router loaders, or Server Components). Do not add another one.
- Local UI state uses `useState` or `useReducer`.
- Derived values are computed during render. Do not copy them into state with `useEffect`.
- An effect synchronizes with a system outside React (subscription, browser API, imperative widget) and returns a cleanup.
- List keys are stable ids from the data, not the array index, when the list can reorder.

## Tests and UI checks

- React Testing Library. Assert on roles, names, and text the user sees.
- Do not assert on component state or CSS class names as the primary check.
- For a flow the user can click through, run the app and check it with Playwright.
- When browser tools are available, exercise the changed path. A screenshot alone is not verification.

## Verify

Use the package manager that matches the lockfile:

```text
npm test
npm run build
```

Replace `npm` with `pnpm` or `yarn` when that lockfile is the one present. Run the lint script only when `package.json` already defines it.
