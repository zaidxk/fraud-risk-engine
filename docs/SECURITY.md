# Security and publication notes

## Repository contents

The ignore rules exclude data and model directories, common dataset/model formats, virtual environments, caches, local notebook output images, environment files, credential files, keys, and local cloud configuration. These rules prevent accidental additions; they do not remove files already committed or guarantee the absence of secrets.

The original notebook is preserved locally and excluded from version control because its outputs contain transaction rows. `notebooks/exploration.publish.ipynb` retains its source cells while removing outputs, execution counts, attachments, and metadata that could embed data. Aggregate results are documented separately. Review regenerated notebooks before staging them; executing the publication notebook can reintroduce data in outputs.

Do not commit the dataset, trained model, environment, credentials, or sensitive request logs. Review staged changes before every push. Dataset provenance and redistribution permission have not been established. No license is assigned by this documentation work.

## Current controls and gaps

The API checks feature presence, unexpected feature keys, finite values, numeric types, and nonnegative Amount. Functional validation does not establish adversarial resistance, fraud evasion resistance, or regulatory compliance.

The application has no API authentication/authorization, rate limiting, request-size policy, audit trail, drift monitoring, or deployment configuration for TLS. Bind to localhost for experimentation. Production use would require controls appropriate to the actual data, users, payment system, and operating environment, as well as independent validation.

Only load trusted joblib files: model deserialization can execute code. Private repository visibility limits sharing but does not make storing credentials or raw transaction data appropriate.
