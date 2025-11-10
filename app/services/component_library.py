"""
ComponentLibrary service - Library of accessible React components with full customization
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class ComponentLibraryService:
    """Service for managing React component library"""
    
    def __init__(self):
        self.components_dir = Path(settings.UPLOAD_DIR) / "component_library"
        self.components_dir.mkdir(parents=True, exist_ok=True)
        self.components_file = self.components_dir / "components.json"
        self._components = self._load_components()
        self._templates = self._load_templates()
    
    def _load_components(self) -> Dict[str, Any]:
        """Load component definitions from file"""
        if self.components_file.exists():
            try:
                with open(self.components_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_components(self):
        """Save component definitions to file"""
        try:
            with open(self.components_file, 'w', encoding='utf-8') as f:
                json.dump(self._components, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving components: {e}")
    
    def _load_templates(self) -> Dict[str, str]:
        """Load component templates"""
        return {
            "Button": self._button_template(),
            "Input": self._input_template(),
            "Card": self._card_template(),
            "Modal": self._modal_template(),
            "Table": self._table_template(),
            "Form": self._form_template(),
            "Select": self._select_template(),
            "Checkbox": self._checkbox_template(),
            "Radio": self._radio_template(),
            "Textarea": self._textarea_template(),
            "Badge": self._badge_template(),
            "Alert": self._alert_template(),
            "Spinner": self._spinner_template(),
            "Tabs": self._tabs_template(),
            "Accordion": self._accordion_template()
        }
    
    def create_component(
        self,
        component_type: str,
        props: Dict[str, Any],
        theme: str = "default",
        custom_code: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a React component
        
        Args:
            component_type: Type of component (Button, Input, Card, etc.)
            props: Component properties
            theme: Theme name (default, dark, light)
            custom_code: Optional custom code override
        
        Returns:
            Dictionary with generated component code
        """
        try:
            template = self._templates.get(component_type)
            if not template:
                return {
                    "success": False,
                    "error": f"Component type '{component_type}' not found"
                }
            
            # Generate component code
            if custom_code:
                component_code = custom_code
            else:
                component_code = self._generate_component_code(
                    component_type,
                    template,
                    props,
                    theme
                )
            
            component_id = f"comp_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Save component
            component_data = {
                "component_id": component_id,
                "component_type": component_type,
                "props": props,
                "theme": theme,
                "code": component_code,
                "created_at": datetime.now().isoformat()
            }
            
            self._components[component_id] = component_data
            self._save_components()
            
            return {
                "success": True,
                "component_id": component_id,
                "component_type": component_type,
                "code": component_code,
                "props": props,
                "theme": theme
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_component_code(
        self,
        component_type: str,
        template: str,
        props: Dict[str, Any],
        theme: str
    ) -> str:
        """Generate component code from template"""
        # Replace template variables with props
        code = template
        
        # Replace theme
        code = code.replace("{{theme}}", theme)
        
        # Replace props
        props_str = self._format_props(props)
        code = code.replace("{{props}}", props_str)
        
        # Replace default props
        default_props = self._get_default_props(component_type)
        default_props_str = self._format_props(default_props)
        code = code.replace("{{defaultProps}}", default_props_str)
        
        return code
    
    def _format_props(self, props: Dict[str, Any]) -> str:
        """Format props for React component"""
        if not props:
            return ""
        
        prop_lines = []
        for key, value in props.items():
            if isinstance(value, str):
                prop_lines.append(f"    {key}=\"{value}\"")
            elif isinstance(value, bool):
                prop_lines.append(f"    {key}={str(value).lower()}")
            elif isinstance(value, (int, float)):
                prop_lines.append(f"    {key}={value}")
            elif isinstance(value, dict):
                prop_lines.append(f"    {key}={json.dumps(value)}")
            elif isinstance(value, list):
                prop_lines.append(f"    {key}={json.dumps(value)}")
            else:
                prop_lines.append(f"    {key}={json.dumps(value)}")
        
        return "\n".join(prop_lines)
    
    def _get_default_props(self, component_type: str) -> Dict[str, Any]:
        """Get default props for component type"""
        defaults = {
            "Button": {"variant": "primary", "size": "medium"},
            "Input": {"type": "text", "placeholder": "Enter text"},
            "Card": {"padding": "medium"},
            "Modal": {"isOpen": False},
            "Table": {"striped": True}
        }
        return defaults.get(component_type, {})
    
    def list_components(self) -> List[Dict[str, Any]]:
        """List all available component types"""
        return [
            {
                "type": comp_type,
                "name": comp_type,
                "description": self._get_component_description(comp_type),
                "props": self._get_component_props(comp_type)
            }
            for comp_type in self._templates.keys()
        ]
    
    def _get_component_description(self, component_type: str) -> str:
        """Get component description"""
        descriptions = {
            "Button": "Clickable button component with multiple variants",
            "Input": "Text input field with validation support",
            "Card": "Container component for content grouping",
            "Modal": "Modal dialog component for overlays",
            "Table": "Data table component with sorting and pagination",
            "Form": "Form container with validation",
            "Select": "Dropdown select component",
            "Checkbox": "Checkbox input component",
            "Radio": "Radio button component",
            "Textarea": "Multi-line text input component",
            "Badge": "Badge component for labels",
            "Alert": "Alert component for notifications",
            "Spinner": "Loading spinner component",
            "Tabs": "Tab navigation component",
            "Accordion": "Accordion component for collapsible content"
        }
        return descriptions.get(component_type, f"{component_type} component")
    
    def _get_component_props(self, component_type: str) -> List[str]:
        """Get available props for component"""
        props_map = {
            "Button": ["label", "variant", "size", "onClick", "disabled", "icon"],
            "Input": ["type", "placeholder", "value", "onChange", "required", "error"],
            "Card": ["title", "children", "padding", "shadow", "border"],
            "Modal": ["isOpen", "onClose", "title", "children", "size"],
            "Table": ["data", "columns", "striped", "hoverable", "sortable"]
        }
        return props_map.get(component_type, [])
    
    # Component templates
    def _button_template(self) -> str:
        return """import React from 'react';
import './Button.css';

const Button = ({ label, variant = 'primary', size = 'medium', onClick, disabled = false, icon, ...props }) => {
  const classes = \`btn btn-\${variant} btn-\${size}\${disabled ? ' btn-disabled' : ''}\`;
  
  return (
    <button
      className={classes}
      onClick={onClick}
      disabled={disabled}
      {...props}
    >
      {icon && <span className="btn-icon">{icon}</span>}
      {label}
    </button>
  );
};

export default Button;"""
    
    def _input_template(self) -> str:
        return """import React from 'react';
import './Input.css';

const Input = ({ type = 'text', placeholder, value, onChange, required = false, error, ...props }) => {
  const classes = \`input\${error ? ' input-error' : ''}\`;
  
  return (
    <div className="input-wrapper">
      <input
        type={type}
        className={classes}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        required={required}
        {...props}
      />
      {error && <span className="input-error-message">{error}</span>}
    </div>
  );
};

export default Input;"""
    
    def _card_template(self) -> str:
        return """import React from 'react';
import './Card.css';

const Card = ({ title, children, padding = 'medium', shadow = true, border = false, ...props }) => {
  const classes = \`card card-padding-\${padding}\${shadow ? ' card-shadow' : ''}\${border ? ' card-border' : ''}\`;
  
  return (
    <div className={classes} {...props}>
      {title && <div className="card-header">
        <h3 className="card-title">{title}</h3>
      </div>}
      <div className="card-body">
        {children}
      </div>
    </div>
  );
};

export default Card;"""
    
    def _modal_template(self) -> str:
        return """import React, { useEffect } from 'react';
import './Modal.css';

const Modal = ({ isOpen, onClose, title, children, size = 'medium', ...props }) => {
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'unset';
    }
    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [isOpen]);
  
  if (!isOpen) return null;
  
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className={\`modal modal-\${size}\`} onClick={(e) => e.stopPropagation()} {...props}>
        <div className="modal-header">
          {title && <h2 className="modal-title">{title}</h2>}
          <button className="modal-close" onClick={onClose}>×</button>
        </div>
        <div className="modal-body">
          {children}
        </div>
      </div>
    </div>
  );
};

export default Modal;"""
    
    def _table_template(self) -> str:
        return """import React, { useState } from 'react';
import './Table.css';

const Table = ({ data = [], columns = [], striped = true, hoverable = true, sortable = false, ...props }) => {
  const [sortColumn, setSortColumn] = useState(null);
  const [sortDirection, setSortDirection] = useState('asc');
  
  const handleSort = (column) => {
    if (!sortable) return;
    if (sortColumn === column) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortColumn(column);
      setSortDirection('asc');
    }
  };
  
  const classes = \`table\${striped ? ' table-striped' : ''}\${hoverable ? ' table-hoverable' : ''}\`;
  
  return (
    <table className={classes} {...props}>
      <thead>
        <tr>
          {columns.map((col, idx) => (
            <th
              key={idx}
              onClick={() => handleSort(col.key)}
              className={sortable ? 'sortable' : ''}
            >
              {col.label}
              {sortColumn === col.key && (
                <span className="sort-indicator">{sortDirection === 'asc' ? '↑' : '↓'}</span>
              )}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {data.map((row, rowIdx) => (
          <tr key={rowIdx}>
            {columns.map((col, colIdx) => (
              <td key={colIdx}>{row[col.key]}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
};

export default Table;"""
    
    def _form_template(self) -> str:
        return """import React, { useState } from 'react';
import './Form.css';

const Form = ({ onSubmit, children, validation, ...props }) => {
  const [errors, setErrors] = useState({});
  
  const handleSubmit = (e) => {
    e.preventDefault();
    if (validation) {
      const validationErrors = validation();
      if (Object.keys(validationErrors).length > 0) {
        setErrors(validationErrors);
        return;
      }
    }
    setErrors({});
    onSubmit(e);
  };
  
  return (
    <form className="form" onSubmit={handleSubmit} {...props}>
      {children}
    </form>
  );
};

export default Form;"""
    
    def _select_template(self) -> str:
        return """import React from 'react';
import './Select.css';

const Select = ({ options = [], value, onChange, placeholder, multiple = false, ...props }) => {
  return (
    <select
      className="select"
      value={value}
      onChange={onChange}
      multiple={multiple}
      {...props}
    >
      {placeholder && <option value="">{placeholder}</option>}
      {options.map((option, idx) => (
        <option key={idx} value={option.value}>
          {option.label}
        </option>
      ))}
    </select>
  );
};

export default Select;"""
    
    def _checkbox_template(self) -> str:
        return """import React from 'react';
import './Checkbox.css';

const Checkbox = ({ label, checked, onChange, disabled = false, ...props }) => {
  return (
    <label className="checkbox-wrapper">
      <input
        type="checkbox"
        className="checkbox"
        checked={checked}
        onChange={onChange}
        disabled={disabled}
        {...props}
      />
      <span className="checkbox-label">{label}</span>
    </label>
  );
};

export default Checkbox;"""
    
    def _radio_template(self) -> str:
        return """import React from 'react';
import './Radio.css';

const Radio = ({ label, value, checked, onChange, disabled = false, ...props }) => {
  return (
    <label className="radio-wrapper">
      <input
        type="radio"
        className="radio"
        value={value}
        checked={checked}
        onChange={onChange}
        disabled={disabled}
        {...props}
      />
      <span className="radio-label">{label}</span>
    </label>
  );
};

export default Radio;"""
    
    def _textarea_template(self) -> str:
        return """import React from 'react';
import './Textarea.css';

const Textarea = ({ placeholder, value, onChange, rows = 4, required = false, error, ...props }) => {
  const classes = \`textarea\${error ? ' textarea-error' : ''}\`;
  
  return (
    <div className="textarea-wrapper">
      <textarea
        className={classes}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        rows={rows}
        required={required}
        {...props}
      />
      {error && <span className="textarea-error-message">{error}</span>}
    </div>
  );
};

export default Textarea;"""
    
    def _badge_template(self) -> str:
        return """import React from 'react';
import './Badge.css';

const Badge = ({ children, variant = 'default', size = 'medium', ...props }) => {
  const classes = \`badge badge-\${variant} badge-\${size}\`;
  
  return (
    <span className={classes} {...props}>
      {children}
    </span>
  );
};

export default Badge;"""
    
    def _alert_template(self) -> str:
        return """import React from 'react';
import './Alert.css';

const Alert = ({ type = 'info', title, children, onClose, ...props }) => {
  const classes = \`alert alert-\${type}\`;
  
  return (
    <div className={classes} {...props}>
      {title && <div className="alert-title">{title}</div>}
      <div className="alert-body">{children}</div>
      {onClose && (
        <button className="alert-close" onClick={onClose}>×</button>
      )}
    </div>
  );
};

export default Alert;"""
    
    def _spinner_template(self) -> str:
        return """import React from 'react';
import './Spinner.css';

const Spinner = ({ size = 'medium', color = 'primary', ...props }) => {
  const classes = \`spinner spinner-\${size} spinner-\${color}\`;
  
  return (
    <div className={classes} {...props}>
      <div className="spinner-circle"></div>
    </div>
  );
};

export default Spinner;"""
    
    def _tabs_template(self) -> str:
        return """import React, { useState } from 'react';
import './Tabs.css';

const Tabs = ({ tabs = [], defaultTab, onChange, ...props }) => {
  const [activeTab, setActiveTab] = useState(defaultTab || tabs[0]?.id);
  
  const handleTabChange = (tabId) => {
    setActiveTab(tabId);
    if (onChange) onChange(tabId);
  };
  
  return (
    <div className="tabs" {...props}>
      <div className="tabs-header">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            className={\`tab-button \${activeTab === tab.id ? 'active' : ''}\`}
            onClick={() => handleTabChange(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </div>
      <div className="tabs-content">
        {tabs.find(tab => tab.id === activeTab)?.content}
      </div>
    </div>
  );
};

export default Tabs;"""
    
    def _accordion_template(self) -> str:
        return """import React, { useState } from 'react';
import './Accordion.css';

const Accordion = ({ items = [], allowMultiple = false, ...props }) => {
  const [openItems, setOpenItems] = useState([]);
  
  const toggleItem = (itemId) => {
    if (allowMultiple) {
      setOpenItems(prev =>
        prev.includes(itemId)
          ? prev.filter(id => id !== itemId)
          : [...prev, itemId]
      );
    } else {
      setOpenItems(prev =>
        prev.includes(itemId) ? [] : [itemId]
      );
    }
  };
  
  return (
    <div className="accordion" {...props}>
      {items.map((item) => (
        <div key={item.id} className="accordion-item">
          <button
            className={\`accordion-header \${openItems.includes(item.id) ? 'open' : ''}\`}
            onClick={() => toggleItem(item.id)}
          >
            {item.title}
            <span className="accordion-icon">{openItems.includes(item.id) ? '−' : '+'}</span>
          </button>
          {openItems.includes(item.id) && (
            <div className="accordion-content">
              {item.content}
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

export default Accordion;"""

