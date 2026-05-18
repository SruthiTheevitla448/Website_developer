class Calculator {
    constructor() {
        this.currentValue = '';
        this.operator = null;
        this.operand1 = null;
        this.operand2 = null;
    }

    add(a, b) {
        return a + b;
    }

    subtract(a, b) {
        return a - b;
    }

    multiply(a, b) {
        return a * b;
    }

    divide(a, b) {
        if (b === 0) {
            alert('Cannot divide by zero');
            return null;
        }
        return a / b;
    }

    clear() {
        this.currentValue = '';
        this.operator = null;
        this.operand1 = null;
        this.operand2 = null;
    }

    calculate() {
        if (this.operand1 !== null && this.operator !== null && this.operand2 !== null) {
            switch (this.operator) {
                case '+':
                    return this.add(this.operand1, this.operand2);
                case '-':
                    return this.subtract(this.operand1, this.operand2);
                case '*':
                    return this.multiply(this.operand1, this.operand2);
                case '/':
                    return this.divide(this.operand1, this.operand2);
                default:
                    return null;
            }
        }
        return null;
    }
}

const calculator = new Calculator();
const display = document.getElementById('display');

function updateDisplay(value) {
    display.innerText = value;
}

function handleNumberClick(number) {
    calculator.currentValue += number;
    updateDisplay(calculator.currentValue);
}

function handleOperatorClick(operator) {
    if (calculator.currentValue !== '') {
        calculator.operand1 = parseFloat(calculator.currentValue);
        calculator.operator = operator;
        calculator.currentValue = '';
        updateDisplay(operator); // Update display with the operator
    }
}

function handleEqualsClick() {
    if (calculator.currentValue !== '') {
        calculator.operand2 = parseFloat(calculator.currentValue);
        const result = calculator.calculate();
        if (result !== null) {
            updateDisplay(result);
            calculator.clear();
        }
    }
}

function handleClearClick() {
    calculator.clear();
    updateDisplay('');
}

// Event listeners for number buttons
for (let i = 0; i <= 9; i++) {
    document.getElementById(`btn-${i}`).addEventListener('click', () => handleNumberClick(i.toString()));
}

// Event listeners for operator buttons
document.getElementById('btn-add').addEventListener('click', () => handleOperatorClick('+'));
document.getElementById('btn-subtract').addEventListener('click', () => handleOperatorClick('-'));
document.getElementById('btn-multiply').addEventListener('click', () => handleOperatorClick('*'));
document.getElementById('btn-divide').addEventListener('click', () => handleOperatorClick('/'));

document.getElementById('btn-equals').addEventListener('click', handleEqualsClick);
document.getElementById('btn-clear').addEventListener('click', handleClearClick);
