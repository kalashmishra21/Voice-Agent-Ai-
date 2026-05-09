import React from 'react';
import './TodoList.css';

function SkeletonItem() {
  return (
    <div className="todo-skeleton">
      <div className="skeleton-box skeleton-check" />
      <div className="skeleton-lines">
        <div className="skeleton-box skeleton-title" />
        <div className="skeleton-box skeleton-meta" />
      </div>
    </div>
  );
}

function TodoList({ todos, loading, onRefresh, onToggle, onDelete }) {
  return (
    <div className="todo-list">
      <div className="todo-header">
        <h2>📝 Your Todos</h2>
        <button onClick={onRefresh} className="refresh-btn" aria-label="Refresh todos">
          🔄 Refresh
        </button>
      </div>

      {loading ? (
        <div className="todos">
          {[1, 2, 3].map(i => <SkeletonItem key={i} />)}
        </div>
      ) : todos.length === 0 ? (
        <div className="empty-state">
          <p>No todos yet! Try saying "Add a task to buy groceries"</p>
        </div>
      ) : (
        <div className="todos">
          {todos.map((todo) => (
            <div key={todo.id} className={`todo-item ${todo.completed ? 'completed' : ''}`}>
              <button
                className="todo-checkbox"
                onClick={() => onToggle(todo.id, !todo.completed)}
                aria-label={todo.completed ? 'Mark as pending' : 'Mark as complete'}
                title={todo.completed ? 'Mark as pending' : 'Mark as complete'}
              >
                {todo.completed ? '✓' : '○'}
              </button>

              <div className="todo-content">
                <div className="todo-task">{todo.task}</div>
                <div className="todo-meta">
                  <span className={`priority priority-${todo.priority}`}>
                    {todo.priority}
                  </span>
                  <span className="todo-id">#{todo.id}</span>
                  {todo.created_at && (
                    <span className="todo-date">
                      {new Date(todo.created_at).toLocaleDateString()}
                    </span>
                  )}
                </div>
              </div>

              <button
                className="todo-delete"
                onClick={() => onDelete(todo.id)}
                aria-label={`Delete todo: ${todo.task}`}
                title="Delete"
              >
                🗑️
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default TodoList;
