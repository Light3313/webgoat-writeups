## Мета: A01 Broken Access Control

Категорія **A01 — Broken Access Control**, урок **Insecure Direct Object References (IDOR)**.

### Середовище
- **Kali Linux**
- **Docker engine** + контейнер **OWASP WebGoat** (`http://127.0.0.1:8085`)
- **Burp Suite** — **Proxy**, **Intruder**, **Repeater**

### Концепція
IDOR виникає, коли застосунок звертається до обʼєкта (запису, файлу, профілю) **напряму за ідентифікатором з запиту** не перевіряючи, чи має цей користувач право на цей обʼєкт.

### Цілі
1. Знайти у відповіді приховані атрибути й свій `userId`.
2. Прочитати профіль іншого користувача, підмінивши id.
3. **Змінити** чужий профіль, зібравши запит на модифікацію вручну.

---

### Основні терміни
* **IDOR (Insecure Direct Object Reference)** — небезпечне пряме посилання на обʼєкт за його id.
* **Authentication vs Authorization** — «хто ти» проти «що тобі дозволено»; IDOR — про відсутню авторизацію.
* **Direct object reference** — id обʼєкта, прямо в запиті (`/profile/2342388`).
* **Intruder / Repeater** — інструменти **Burp** для перебору та ручної правки запитів.

---

### Хід виконання

**1. Логінимось в урок.** Сторінка *Authenticate First, Abuse Authorization Later*, креди з завдання — tom : cat.

![1](images/insecure-direct-object-references/1.png)

**2. Дивимось свій профіль.** Тиснемо **View Profile** — на екрані лише `name`, `color`, `size`. Завдання просить назвати **два атрибути**, які є у відповіді сервера, але на сторінці не показані.

![2](images/insecure-direct-object-references/2.png)

**3. Дивимось на сиру відповідь у Burp.** Перехоплюємо `GET /WebGoat/IDOR/profile` — у JSON видно два поля, про які йдеться в завданні: **`role`** і **`userId`**. Наш id — `2342384`:
```sh
{"role":3,"color":"yellow","size":"small","name":"Tom Cat","userId":"2342384"}
```

![3](images/insecure-direct-object-references/3.png)

**4. Відкриваємо свій профіль за прямим посиланням.** Ендпоінт RESTful, тож той самий обʼєкт доступний і за явним id у шляху:
```sh
WebGoat/IDOR/profile/2342384
```
Сервер віддає наш профіль — `Congratulations, you have used the alternate Url/route...`.

![4](images/insecure-direct-object-references/4.png)

**5. Робота з чужим профілем.** Наступний крок просить **переглянути й відредагувати** профіль іншого користувача (**Buffalo Bill**): взяти той самий запит і змінити метод, шлях і тіло.

![5](images/insecure-direct-object-references/5.png)

**6. Шукаємо id іншого бзера брутфорсом.** id іншого юезра не рівно на рівно `+1`, тож кидаємо `GET /WebGoat/IDOR/profile/2342384` в Intruder, `§§` на id, Payload Numbers, From 2342300 To 2342399:

![6](images/insecure-direct-object-references/6.png)

**7. Шукаємо чужий профіль.** **Start attack**, сортуємо за довжиною відповіді — вибивається payload **2342388** (довжина 448 проти 384/453). Відповідь:
```sh
"feedback":"Well done, you found someone else's profile",
"output":"{role=3, color=brown, size=large, name=Buffalo Bill, userId=2342388}"
```

![7](images/insecure-direct-object-references/7.png)

**8. Редагуємо чужий профіль (IDOR на запис).** Кнопки для цього в UI немає — збираємо запит **вручну** у **Repeater**: беремо базовий запит, метод змінюємо на **PUT**, шлях `/profile/2342388`, видаляємо зайві хедери, ставимо `Content-Type: application/json` і тіло за схемою з кроку 7 — знижуємо `role` до `1` і міняємо `color` на `red`:

![8](images/insecure-direct-object-references/8.png)

Сервер приймає зміну:
```sh
"feedback":"Well done, you have modified someone else's profile",
"output":"{role=1, color=red, size=large, name=Buffalo Bill, userId=2342388}"
```

Повертаємось у WebGoat і отримуємо зелену позначку:

![9](images/insecure-direct-object-references/9.png)

Завдання пройдено, чужий акаунт знайдено та змінено.
