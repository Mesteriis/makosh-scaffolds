# Third-party notices

Code and texts of others that this repository's templates carry. A project made from a template lists what it
carries in its own THIRD_PARTY_NOTICES.md.

## Django's project template, in the django-uv template

- Source: Django 6.1, `django/conf/project_template` (what `django-admin startproject` writes): https://github.com/django/django
- Used in: `templates/django-uv/files/src/web/` — `manage.py`, `config/wsgi.py`, `config/asgi.py` and the lists of `config/settings.py` (installed apps, middleware, templates, password validators) follow the template; the settings read from the environment, the test settings and the rest are this repository's own.
- License: BSD-3-Clause, Copyright (c) Django Software Foundation and individual contributors. All rights reserved. Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met: (1) redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer; (2) redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution; (3) neither the name of Django nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission. THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## Examples from the Celery and aiogram documentation, in the templates

- Source: Celery's "First steps with Django" (https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html, the `proj/proj/celery.py` module and its import in `__init__.py`) and aiogram's "Testing" page (https://docs.aiogram.dev/en/latest/dispatcher/testing.html, the `bot_dispatcher` fixture and a test driving `bot_user` and `bot_chat`).
- Used in: `templates/django-uv/files/src/web/config/celery.py` and `config/__init__.py` (with type hints), and `templates/python-service-uv/files/src/bot/tests/test_bot.py` (with a router built per dispatcher).
- License: Celery — BSD-3-Clause, Copyright (c) 2017-2026 Asif Saif Uddin, core team & contributors; (c) 2015-2016 Ask Solem & contributors; (c) 2012-2014 GoPivotal, Inc.; (c) 2009-2012 Ask Solem and individual contributors (the conditions and disclaimer are those quoted for Django above, with Celery's name for Django's); aiogram — MIT, Copyright (c) 2017 - present Alex Root Junior.

## License texts in common/

`common/files/LICENSE.MIT` and `common/files/LICENSE.Apache-2.0` are the texts a new project's LICENSE gets: the MIT License, with the copyright
line as a template, and the Apache License, Version 2.0, terms and conditions as published by the Apache Software
Foundation (taken from the TypeScript package's `LICENSE.txt`, line ends normalised). License texts are reproduced
verbatim so they can be applied to other works; they carry no code.

## The Gradle wrapper, in the android-compose-app template

- Source: Gradle 9.9.3 (https://gradle.org), written by `gradle wrapper --gradle-version 9.9.3 --distribution-type bin` with the distribution's SHA-256 from services.gradle.org; `gradle-wrapper.jar` has the SHA-256 `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8` that services.gradle.org publishes for it.
- Used in: `templates/android-compose-app/files/gradlew`, `gradlew.bat`, `gradle/wrapper/gradle-wrapper.jar` and `gradle/wrapper/gradle-wrapper.properties`, as they are; a project made from the template lists them in its own THIRD_PARTY_NOTICES.md.
- License: Apache-2.0, Copyright © 2015 the original authors (Gradle).

## The client of @hey-api/openapi-ts, in the fullstack-uv-vue template

- Source: @hey-api/openapi-ts 0.99.0 from npm (https://github.com/hey-api/openapi-ts), its output for the template's OpenAPI documents.
- Used in: `modules/frontend-api-client/files/src/frontend/shared/api/generated/` — `client/`, `core/` and `client.gen.ts` are the generator's `fetch` client as it copies it; `index.ts`, `sdk.gen.ts` and `types.gen.ts` are written from the template's documents. A project made with `contract` lists the client in its own THIRD_PARTY_NOTICES.md.
- License: MIT, Copyright (c) Hey API. Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
