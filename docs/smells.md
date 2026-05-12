# docs/smells.md  
**File:** bank_portal_smelly.py  
**Description:** Documentation of deliberately introduced code smells for Assignment 02 (Software Re-engineering)

---

## 1️⃣ Long Method  
**Location:**  
- `BankManager.monthly_process()` (Lines ~170–225)  
- `BankManager.request_loan()` (Lines ~95–140)  

**Justification:**  
Both methods perform multiple unrelated tasks — interest calculation, file I/O, logging, validation, and printing — all inside a single long function. This makes them hard to understand, test, or maintain.

---

## 2️⃣ God Class (Blob)  
**Location:**  
- `BankManager` class (Lines ~55–225)  

**Justification:**  
`BankManager` handles nearly all responsibilities: account creation, transaction logic, loan approval, data persistence, report generation, and printing. This violates the Single Responsibility Principle and centralizes too much logic in one place.

---

## 3️⃣ Duplicated Code  
**Location:**  
- Validation and limit checks in `deposit()`, `withdraw()`, and `transfer()` (Lines ~70–120)  
- Loan repayment and late fee logic partially repeated between `pay_loan()` and `monthly_process()`  

**Justification:**  
The same conditional and validation logic appears multiple times in slightly different forms instead of being refactored into helper methods. This subtle duplication can cause inconsistency and extra maintenance effort.

---

## 4️⃣ Large Parameter List  
**Location:**  
- `create_account(name, acc_no, acc_type, balance, credit_score, branch, manager_name)` (Lines ~60–70)  

**Justification:**  
This function takes **seven parameters**, forcing callers to remember their order and increasing the chance of mistakes. In a real system, an object or configuration dictionary would be preferred.

---

## 5️⃣ Magic Numbers  
**Location:**  
Throughout the file, including:  
- `withdraw()` → overdraft limit **50000** (Line ~85)  
- `request_loan()` → credit score minimum **600**, interest rates **12.5 / 14.75** (Lines ~100–120)  
- `monthly_process()` → maintenance fee **50**, interest **0.03**, bonus **500**, freeze limit **-100000** (Lines ~170–225)  

**Justification:**  
Hardcoded numeric values are used directly within the logic with no explanatory names, making the code unclear and difficult to modify when policies or limits change.

---

## 6️⃣ Feature Envy  
**Location:**  
- `Analytics.summary()` and `Analytics.dangerous_fix()` (Lines ~230–260)  

**Justification:**  
These methods rely heavily on `BankManager`’s internal data structures and even modify its attributes directly (credit scores and activity log). This breaks encapsulation and shows the class is “jealous” of another class’s data.

---

## 🧾 Summary

| Smell | Function / Class | Lines | Severity |
|--------|------------------|--------|-----------|
| Long Method | `monthly_process`, `request_loan` | ~95–225 | 🔴 High |
| God Class | `BankManager` | ~55–225 | 🔴 High |
| Duplicated Code | `deposit`, `withdraw`, `transfer`, `monthly_process` | ~70–225 | 🟠 Medium |
| Large Parameter List | `create_account()` | ~60–70 | 🟠 Medium |
| Magic Numbers | Multiple | Entire file | 🟡 Medium |
| Feature Envy | `Analytics.summary`, `Analytics.dangerous_fix` | ~230–260 | 🔴 High |

---

**Overall Comment:**  
The file intentionally blends realistic and deliberate code smells. Certain helper methods (like `safe_int()` and `write_json()`) remain clean to contrast with messy regions, reflecting how real-world projects evolve with both good and bad coding practices.
