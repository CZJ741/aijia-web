<script setup lang="ts">
import { computed, ref, useId } from 'vue'

const props = withDefaults(
  defineProps<{
    modelValue: string
    label?: string
    placeholder?: string
    type?: string
    error?: string
    maxlength?: number
    disabled?: boolean
    autocomplete?: string
    inputmode?: 'search' | 'text' | 'url' | 'none' | 'email' | 'tel' | 'numeric' | 'decimal'
  }>(),
  { type: 'text', autocomplete: 'off' },
)

const emit = defineEmits<{
  'update:modelValue': [value: string]
  blur: [event: FocusEvent]
  enter: [event: KeyboardEvent]
}>()

const id = useId()
const focused = ref(false)
const raised = computed(() => focused.value || Boolean(props.modelValue))

function onInput(event: Event): void {
  emit('update:modelValue', (event.target as HTMLInputElement).value)
}

function onBlur(event: FocusEvent): void {
  focused.value = false
  emit('blur', event)
}
</script>

<template>
  <div class="field" :class="{ 'is-raised': raised, 'has-error': error, 'is-disabled': disabled }">
    <label :for="id">{{ label }}</label>
    <input
      :id="id"
      :value="modelValue"
      :type="type"
      :placeholder="focused ? placeholder : ''"
      :maxlength="maxlength"
      :disabled="disabled"
      :autocomplete="autocomplete"
      :inputmode="inputmode"
      @input="onInput"
      @focus="focused = true"
      @blur="onBlur"
      @keyup.enter="emit('enter', $event)"
    />
    <p v-if="error" class="error-text">{{ error }}</p>
  </div>
</template>

<style scoped>
.field {
  position: relative;
  padding-top: 18px;
}

.field label {
  position: absolute;
  top: 19px;
  left: 14px;
  font-size: var(--fs-base);
  color: rgb(var(--text-3));
  pointer-events: none;
  transform-origin: left center;
  transition:
    top var(--dur-micro) var(--ease-silk),
    font-size var(--dur-micro) var(--ease-silk),
    color var(--dur-micro) var(--ease-silk);
}

.field.is-raised label {
  top: 0;
  font-size: var(--fs-xs);
  color: rgb(var(--brand));
  letter-spacing: 0.04em;
}

.field input {
  width: 100%;
  height: 52px;
  padding: 0 14px;
  border: 1px solid rgb(var(--border-strong));
  border-radius: var(--r-sm);
  background: rgb(var(--surface) / 0.75);
  color: rgb(var(--text));
  outline: none;
  transition:
    border-color var(--dur-base) var(--ease-silk),
    box-shadow var(--dur-base) var(--ease-silk),
    background-color var(--dur-base) var(--ease-silk);
}

.field input::placeholder {
  color: rgb(var(--text-3) / 0.65);
}

.field input:focus {
  border-color: rgb(var(--gold-400));
  background: rgb(var(--surface));
  box-shadow:
    0 0 0 3px rgb(var(--gold-400) / 0.12),
    0 0 20px rgb(var(--gold-400) / 0.1);
}

.field.has-error input {
  border-color: rgb(var(--danger) / 0.7);
  animation: shake 320ms var(--ease-silk);
}

.field.has-error label {
  color: rgb(var(--danger));
}

.field.is-disabled input {
  opacity: 0.55;
  cursor: not-allowed;
}

.error-text {
  margin-top: var(--sp-1);
  padding-left: var(--sp-2);
  font-size: var(--fs-xs);
  color: rgb(var(--danger));
}

@keyframes shake {
  0%,
  100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-5px);
  }
  50% {
    transform: translateX(4px);
  }
  75% {
    transform: translateX(-2px);
  }
}
</style>
