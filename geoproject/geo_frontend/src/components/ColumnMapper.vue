<template>
  <div class="column-mapper">
    <h2 class="mapper-title">Select Import Mode</h2>

    <div class="import-modes">
      <label v-for="(label, key) in importModes" :key="key" class="mode-option">
        <input type="radio" name="importMode" :value="key" v-model="selectedMode" />
        <span>{{ label }}</span>
      </label>
    </div>

    <div v-if="columns.length && selectedMode" class="mapping-section">
      <h3 class="section-title">Map Columns</h3>

      <!-- WKT Mode -->
      <div v-if="selectedMode === 'wkt'" class="field-group">
        <label>
          Label (optional)
          <select v-model="mapping.name">
            <option value="">--- Select ---</option>
            <option v-for="col in columns" :key="col" :value="col">{{ col }}</option>
          </select>
        </label>
        <label>
          WKT (required)
          <select v-model="mapping.wkt">
            <option value="">--- Select ---</option>
            <option v-for="col in columns" :key="col" :value="col">{{ col }}</option>
          </select>
        </label>
      </div>

      <!-- XY Mode -->
      <div v-else-if="selectedMode === 'xy'" class="field-group">
        <label>
          Label (optional)
          <select v-model="mapping.name">
            <option value="">--- Select ---</option>
            <option v-for="col in columns" :key="col" :value="col">{{ col }}</option>
          </select>
        </label>
        <label>
          X (required)
          <select v-model="mapping.x">
            <option value="">--- Select ---</option>
            <option v-for="col in columns" :key="col" :value="col">{{ col }}</option>
          </select>
        </label>
        <label>
          Y (required)
          <select v-model="mapping.y">
            <option value="">--- Select ---</option>
            <option v-for="col in columns" :key="col" :value="col">{{ col }}</option>
          </select>
        </label>
      </div>

      <!-- Coordinates List Mode -->
      <div v-else-if="selectedMode === 'coords_list'" class="field-group">
        <label>
          Label (optional)
          <select v-model="mapping.name">
            <option value="">--- Select ---</option>
            <option v-for="col in columns" :key="col" :value="col">{{ col }}</option>
          </select>
        </label>
        <label>
          Coordinates Column (required)
          <select v-model="mapping.coord">
            <option value="">--- Select ---</option>
            <option v-for="col in columns" :key="col" :value="col">{{ col }}</option>
          </select>
        </label>
      </div>

      <!-- Common Controls -->
      <label class="max-features">
        Max Features:
        <input type="number" v-model.number="pointLimit" min="1" max="5000" />
      </label>

      <button class="import-btn" @click="submitMapping">Import</button>
    </div>
  </div>
</template>

<script>
export default {
  name: "ColumnMapper",
  props: {
    columns: { type: Array, required: true },
    fileId: { type: Number, required: true },
  },
  emits: ["imported"],
  data() {
    return {
      selectedMode: "",
      mapping: {},
      pointLimit: 100,
      importModes: {
        wkt: "WKT Geometry Column",
        xy: "X/Y Point Coordinate Columns (Points Only)",
        coords_list: "Single Coordinate Column (Points Only)",
      },
    };
  },
  methods: {
    submitMapping() {
      if (!this.selectedMode) return alert("Select import mode");

      // Send "coord" to backend when using coords_list mode
      let geomType = this.selectedMode === 'coords_list' ? 'coord' : this.selectedMode;

      this.$emit("imported", {
        fileId: this.fileId,
        geomType: geomType,
        mapping: this.mapping,
        pointLimit: this.pointLimit,
      });
    },
  },
};
</script>

<style scoped>
.column-mapper {
  background: #fff;
  border-radius: 16px;
  border: 1px solid #f0f0f0;
  padding: 1.5rem 1.75rem;
  margin-top: 1.5rem;
  box-shadow: 0 4px 10px rgba(0,0,0,0.03);
  max-width: 420px;
  width: 100%;
}

.mapper-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #ff7a00;
  margin-bottom: 1rem;
}

.import-modes {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.mode-option {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  background: #fff8f0;
  border: 1px solid #ffd8b3;
  border-radius: 8px;
  padding: 0.5rem 0.7rem;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.mode-option input[type="radio"] {
  accent-color: #ff7a00;
}

.mode-option:hover {
  background: #fff4e6;
  border-color: #ffc188;
}

.mapping-section {
  margin-top: 1.5rem;
}

.section-title {
  font-size: 1rem;
  font-weight: 500;
  color: #555;
  margin-bottom: 0.8rem;
}

.field-group {
  display: grid;
  gap: 0.7rem;
  margin-bottom: 1.2rem;
}

label {
  display: flex;
  flex-direction: column;
  font-size: 0.87rem;
  color: #555;
}

select,
input[type="number"] {
  padding: 0.45rem 0.6rem;
  border-radius: 8px;
  border: 1px solid #ddd;
  font-size: 0.87rem;
  outline: none;
  transition: all 0.2s ease;
}

select:focus,
input[type="number"]:focus {
  border-color: #ff7a00;
  box-shadow: 0 0 0 2px rgba(255, 122, 0, 0.15);
}

.max-features {
  margin-bottom: 1rem;
}

.import-btn {
  background: #ff7a00;
  color: white;
  border: none;
  padding: 0.55rem 1.2rem;
  border-radius: 8px;
  font-size: 0.92rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s ease, transform 0.15s ease;
}

.import-btn:hover {
  background: #e66e00;
  transform: translateY(-1px);
}
</style>
