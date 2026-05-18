document.getElementById('add-task-button').addEventListener('click', addTask);

function addTask() {
    // Retrieve the value from the input element
    const taskInput = document.getElementById('new-task-input');
    const taskText = taskInput.value.trim();

    // Check if the input is not empty
    if (taskText !== '') {
        // Create a new <li> element
        const newTask = document.createElement('li');

        // Create a text node for the task text
        const taskTextNode = document.createTextNode(taskText);
        newTask.appendChild(taskTextNode);

        // Add click event to toggle completion
        newTask.addEventListener('click', toggleTaskCompletion);

        // Create a delete button
        const deleteButton = document.createElement('button');
        deleteButton.textContent = 'Delete';
        deleteButton.addEventListener('click', deleteTask);
        newTask.appendChild(deleteButton);

        // Append the new <li> element to the <ul> element
        document.getElementById('task-list').appendChild(newTask);

        // Clear the input field
        taskInput.value = '';
    }
}

function toggleTaskCompletion(event) {
    const taskItem = event.target;
    taskItem.classList.toggle('completed');
}

function deleteTask(event) {
    // Prevent the click event from bubbling up to the <li> element
    event.stopPropagation();
    // Remove the <li> element from the <ul> element
    const taskItem = event.target.parentElement;
    taskItem.parentElement.removeChild(taskItem);
}