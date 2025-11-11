import React from "react";
import { List, Datagrid, TextField, NumberField, EditButton, Edit, SimpleForm, TextInput, NumberInput, Create } from "react-admin";

export const ProductList = (props) => (
  <List {...props}>
    <Datagrid rowClick="edit">
      <TextField source="_id" />
      <TextField source="name" />
      <NumberField source="price" />
      <TextField source="desc" />
      <EditButton />
    </Datagrid>
  </List>
);

export const ProductEdit = (props) => (
  <Edit {...props}>
    <SimpleForm>
      <TextInput source="name" />
      <NumberInput source="price" />
      <TextInput source="desc" />
      <TextInput source="img" />
    </SimpleForm>
  </Edit>
);

export const ProductCreate = (props) => (
  <Create {...props}>
    <SimpleForm>
      <TextInput source="name" />
      <NumberInput source="price" />
      <TextInput source="desc" />
      <TextInput source="img" />
    </SimpleForm>
  </Create>
);

export default {
  list: ProductList,
  edit: ProductEdit,
  create: ProductCreate,
};
