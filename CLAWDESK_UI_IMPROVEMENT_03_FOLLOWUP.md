# UI Improvement 03 — close reviewed gaps

Inspect current implementation and tests before edits. Preserve all working routes and behavior.

Close the explicit user-request gaps where safely achievable:
1) Make wizard stages visibly cover the requested eight content steps (business information; industry selection; location/contact; service/product; staff/hours; channel preferences; assistant setup; review/activation). If account creation is a separate prerequisite, label it separately rather than merging/replacing those eight steps. Keep server-side draft persistence/resume, validation, owner confirmation and tenant isolation.
2) Include every requested industry in selection: salons/barbers, garages, real estate, restaurants, hotels, retail, healthcare, education, logistics, agriculture, professional services, general SME, custom business. Persist custom/category selection. Do not imply those templates have specialized workflows unless implemented; clearly note template-specific scope.
3) Add a bounded conversational setup helper using only user-entered text and deterministic local parsing/suggestions (no claimed LLM). Generate a suggested business description/instructions and draft fields where safe; owner can edit/review and explicitly confirm before activation. Do not invent price/hours or write unconfirmed values.
4) Add a clearly marked isolated, read-only demo experience using synthetic, static sample business/workflow data only, with no access to live tenant/customer records or mutating endpoints. If security architecture prevents safe demo, omit and document why.
5) Add automated tests covering homepage/demo isolation, full requested industry list, wizard step structure, saved suggestion confirmation, all existing API flows and tests.
6) Update README/BUILD_STATUS honestly; run npm run check and Compose validation. No Docker build/deploy. Keep all writes inside project.