import React from "react";
import { List, Datagrid, TextField, EditButton, Edit, SimpleForm, TextInput, SelectInput } from "react-admin";

export const OrderList = (props) => (
  <List {...props}>
    <Datagrid rowClick="edit">
      <TextField source="_id" />
      <TextField source="product_id" />
      <TextField source="name" />
      <TextField source="phone" />
      <TextField source="status" />
      <EditButton />
    </Datagrid>
  </List>
);

export const OrderEdit = (props) => (
  <Edit {...props}>
    <SimpleForm>
      <TextInput source="product_id" />
      <TextInput source="name" />
      <TextInput source="phone" />
      <SelectInput source="status" choices={[
        { id: 'new', name: 'new' },
        { id: 'processing', name: 'processing' },
        { id: 'done', name: 'done' },
        { id: 'cancelled', name: 'cancelled' },
      ]} />
      <TextInput source="note" />
    </SimpleForm>
  </Edit>
);

export default {
  list: OrderList,
  edit: OrderEdit,
};
