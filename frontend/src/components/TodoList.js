import React from 'react';
import './TodoList.css';

function TodoList({ todos, onRefresh }) {
  return (
    <div className="todo-list">
      <div className="todo-header">
        <h2>📝 Your Todos</h2>
        <button onClick={onRefresh} className="refresh-btn">🔄 Refresh</button>
      </div>
      
      {todos.length === 0 ? (
        <div className="empty-state">
          <p>No todos yet! Try saying "Add a task to buy groceries"</p>
        </div>
      ) : (
        <div className="todos">
          {todos.map((todo) => (
            <div key={todo.id} className={`todo-item ${todo.completed ? 'completed' : ''}`}>
              <div className="todo-checkbox">
                {todo.completed ? '✓' : '○'}
              </div>
              <div className="todo-content">
                <div className="todo-task">{todo.task}</div>
                <div className="todo-meta">
                  <span className={`priority priority-${todo.priority}`}>
                    {todo.priority}
                  </span>
                  <span className="todo-id">ID: {todo.id}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default TodoList;
