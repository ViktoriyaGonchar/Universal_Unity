"""
ReactNative Components service - Ready UI components for React Native
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class ReactNativeComponentsService:
    """Service for React Native component library"""
    
    def __init__(self):
        self.components_dir = Path(settings.UPLOAD_DIR) / "reactnative_components"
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
            "TextInput": self._textinput_template(),
            "Card": self._card_template(),
            "List": self._list_template(),
            "Modal": self._modal_template(),
            "Image": self._image_template(),
            "Switch": self._switch_template(),
            "Picker": self._picker_template(),
            "FlatList": self._flatlist_template(),
            "ScrollView": self._scrollview_template()
        }
    
    def create_component(
        self,
        component_type: str,
        props: Dict[str, Any],
        style: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a React Native component
        
        Args:
            component_type: Type of component
            props: Component properties
            style: Optional custom styles
        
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
            component_code = self._generate_component_code(
                component_type,
                template,
                props,
                style
            )
            
            component_id = f"rn_comp_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Save component
            component_data = {
                "component_id": component_id,
                "component_type": component_type,
                "props": props,
                "style": style or {},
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
                "props": props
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
        style: Optional[Dict[str, Any]]
    ) -> str:
        """Generate component code from template"""
        code = template
        
        # Replace props
        props_str = self._format_props(props)
        code = code.replace("{{props}}", props_str)
        
        # Replace styles
        if style:
            style_str = self._format_styles(style)
            code = code.replace("{{styles}}", style_str)
        else:
            code = code.replace("{{styles}}", "{}")
        
        return code
    
    def _format_props(self, props: Dict[str, Any]) -> str:
        """Format props for React Native component"""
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
    
    def _format_styles(self, styles: Dict[str, Any]) -> str:
        """Format styles for React Native"""
        style_lines = []
        for key, value in styles.items():
            if isinstance(value, (int, float)):
                style_lines.append(f"    {key}: {value},")
            elif isinstance(value, str):
                style_lines.append(f"    {key}: '{value}',")
            else:
                style_lines.append(f"    {key}: {json.dumps(value)},")
        
        return "\n".join(style_lines)
    
    def list_components(self) -> List[Dict[str, Any]]:
        """List all available component types"""
        return [
            {
                "type": comp_type,
                "name": comp_type,
                "description": self._get_component_description(comp_type)
            }
            for comp_type in self._templates.keys()
        ]
    
    def _get_component_description(self, component_type: str) -> str:
        """Get component description"""
        descriptions = {
            "Button": "Touchable button component with press handling",
            "TextInput": "Text input field for user input",
            "Card": "Container component for content",
            "List": "List component for displaying items",
            "Modal": "Modal overlay component",
            "Image": "Image display component",
            "Switch": "Toggle switch component",
            "Picker": "Dropdown picker component",
            "FlatList": "Optimized list component for large datasets",
            "ScrollView": "Scrollable view component"
        }
        return descriptions.get(component_type, f"{component_type} component")
    
    # Component templates
    def _button_template(self) -> str:
        return """import React from 'react';
import { TouchableOpacity, Text, StyleSheet } from 'react-native';

const Button = ({ title, onPress, disabled = false, ...props }) => {
  return (
    <TouchableOpacity
      style={[styles.button, disabled && styles.buttonDisabled]}
      onPress={onPress}
      disabled={disabled}
      {...props}
    >
      <Text style={styles.buttonText}>{title}</Text>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  button: {
    backgroundColor: '#007AFF',
    padding: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.5,
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
});

export default Button;"""
    
    def _textinput_template(self) -> str:
        return """import React from 'react';
import { TextInput, StyleSheet } from 'react-native';

const CustomTextInput = ({ placeholder, value, onChangeText, secureTextEntry = false, ...props }) => {
  return (
    <TextInput
      style={styles.input}
      placeholder={placeholder}
      value={value}
      onChangeText={onChangeText}
      secureTextEntry={secureTextEntry}
      {...props}
    />
  );
};

const styles = StyleSheet.create({
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    backgroundColor: '#fff',
  },
});

export default CustomTextInput;"""
    
    def _card_template(self) -> str:
        return """import React from 'react';
import { View, StyleSheet } from 'react-native';

const Card = ({ children, ...props }) => {
  return (
    <View style={styles.card} {...props}>
      {children}
    </View>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 16,
    margin: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
});

export default Card;"""
    
    def _list_template(self) -> str:
        return """import React from 'react';
import { FlatList, View, Text, StyleSheet } from 'react-native';

const List = ({ data = [], renderItem, ...props }) => {
  return (
    <FlatList
      data={data}
      renderItem={renderItem || (({ item }) => (
        <View style={styles.listItem}>
          <Text>{item.title || item}</Text>
        </View>
      ))}
      keyExtractor={(item, index) => index.toString()}
      {...props}
    />
  );
};

const styles = StyleSheet.create({
  listItem: {
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
});

export default List;"""
    
    def _modal_template(self) -> str:
        return """import React from 'react';
import { Modal, View, StyleSheet } from 'react-native';

const CustomModal = ({ visible, onClose, children, ...props }) => {
  return (
    <Modal
      visible={visible}
      transparent={true}
      animationType="slide"
      onRequestClose={onClose}
      {...props}
    >
      <View style={styles.modalOverlay}>
        <View style={styles.modalContent}>
          {children}
        </View>
      </View>
    </Modal>
  );
};

const styles = StyleSheet.create({
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  modalContent: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 20,
    width: '80%',
    maxHeight: '80%',
  },
});

export default CustomModal;"""
    
    def _image_template(self) -> str:
        return """import React from 'react';
import { Image, StyleSheet } from 'react-native';

const CustomImage = ({ source, ...props }) => {
  return (
    <Image
      source={source}
      style={styles.image}
      {...props}
    />
  );
};

const styles = StyleSheet.create({
  image: {
    width: 100,
    height: 100,
    resizeMode: 'cover',
  },
});

export default CustomImage;"""
    
    def _switch_template(self) -> str:
        return """import React from 'react';
import { Switch } from 'react-native';

const CustomSwitch = ({ value, onValueChange, ...props }) => {
  return (
    <Switch
      value={value}
      onValueChange={onValueChange}
      {...props}
    />
  );
};

export default CustomSwitch;"""
    
    def _picker_template(self) -> str:
        return """import React, { useState } from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';

const Picker = ({ items = [], selectedValue, onValueChange, ...props }) => {
  const [isOpen, setIsOpen] = useState(false);
  
  return (
    <View style={styles.picker}>
      <TouchableOpacity
        style={styles.pickerButton}
        onPress={() => setIsOpen(!isOpen)}
        {...props}
      >
        <Text>{selectedValue || 'Select...'}</Text>
      </TouchableOpacity>
      {isOpen && (
        <View style={styles.pickerOptions}>
          {items.map((item, index) => (
            <TouchableOpacity
              key={index}
              style={styles.pickerOption}
              onPress={() => {
                onValueChange(item.value);
                setIsOpen(false);
              }}
            >
              <Text>{item.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  picker: {
    position: 'relative',
  },
  pickerButton: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    backgroundColor: '#fff',
  },
  pickerOptions: {
    position: 'absolute',
    top: '100%',
    left: 0,
    right: 0,
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    marginTop: 4,
    zIndex: 1000,
  },
  pickerOption: {
    padding: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
});

export default Picker;"""
    
    def _flatlist_template(self) -> str:
        return """import React from 'react';
import { FlatList, StyleSheet } from 'react-native';

const CustomFlatList = ({ data = [], renderItem, keyExtractor, ...props }) => {
  return (
    <FlatList
      data={data}
      renderItem={renderItem}
      keyExtractor={keyExtractor || ((item, index) => index.toString())}
      style={styles.list}
      {...props}
    />
  );
};

const styles = StyleSheet.create({
  list: {
    flex: 1,
  },
});

export default CustomFlatList;"""
    
    def _scrollview_template(self) -> str:
        return """import React from 'react';
import { ScrollView, StyleSheet } from 'react-native';

const CustomScrollView = ({ children, ...props }) => {
  return (
    <ScrollView
      style={styles.scrollView}
      contentContainerStyle={styles.contentContainer}
      {...props}
    >
      {children}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  scrollView: {
    flex: 1,
  },
  contentContainer: {
    padding: 16,
  },
});

export default CustomScrollView;"""

