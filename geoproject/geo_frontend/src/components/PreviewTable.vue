<template>
  <div v-if="columns.length && rows.length" class="preview-table">
    <h3 class="preview-title">Preview</h3>
    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th v-for="col in columns" :key="col">{{ col }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, idx) in rows" :key="idx">
            <td v-for="col in columns" :key="col">{{ row[col] }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
export default {
  name: "PreviewTable",
  props: {
    columns: { type: Array, required: true },
    rows: { type: Array, required: true },
  },
};
</script>

<style scoped>
.preview-table {
  margin-top: 1rem;
  background: #fff;
  border-radius: 8px;
  padding: 0.8rem 1rem;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
  border: 1px solid #f0f0f0;
}

.preview-title {
  margin-bottom: 0.5rem;
  font-size: 1rem;
  font-weight: 600;
  color: #ff7a00; /* subtle orange accent */
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.85rem; /* shorter look */
  table-layout: fixed; /* keeps it wider without breaking layout */
}

th {
  background-color: #fff6f0; /* soft orange tint */
  color: #333;
  padding: 0.4rem 0.6rem;
  text-align: left;
  font-weight: 600;
  border-bottom: 1.5px solid #ffdab8;
}

td {
  padding: 0.4rem 0.6rem;
  border-bottom: 1px solid #f5f5f5;
  color: #555;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

tr:hover td {
  background-color: #fff9f5;
  transition: background-color 0.15s ease;
}
</style>
