"use strict";

function parseJsonField(form, name) {
  return JSON.parse(form.elements.namedItem(name).value);
}

function payloadFor(form) {
  const kind = form.dataset.kind;
  if (kind === "expression") {
    return {
      expression: form.elements.namedItem("expression").value,
      variables: parseJsonField(form, "variables"),
    };
  }
  if (kind === "dmn") {
    return {
      inputs: parseJsonField(form, "inputs"),
      rules: parseJsonField(form, "rules"),
      hit_policy: form.elements.namedItem("hit_policy").value,
    };
  }
  if (kind === "workflow") {
    return {
      request_id: form.elements.namedItem("request_id").value,
      amount: Number(form.elements.namedItem("amount").value),
      finance_threshold: Number(form.elements.namedItem("finance_threshold").value),
      manager_approved: form.elements.namedItem("manager_approved").value === "true",
      finance_approved: form.elements.namedItem("finance_approved").value === "true",
      vendor_outcome: form.elements.namedItem("vendor_outcome").value,
      persistence_outcome: form.elements.namedItem("persistence_outcome").value,
    };
  }
  return {
    scenario: form.elements.namedItem("scenario").value,
    action: form.elements.namedItem("action").value,
  };
}

async function submitSimulation(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const output = form.querySelector(".simulation-result");
  output.textContent = "Đang chạy local simulation…";
  try {
    const response = await fetch(form.dataset.endpoint, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payloadFor(form)),
    });
    const body = await response.json();
    output.textContent = JSON.stringify(body, null, 2);
    if (!response.ok) {
      output.classList.add("is-error");
    } else {
      output.classList.remove("is-error");
      if (form.dataset.kind === "workflow") prepareWorkflowStage(body);
    }
  } catch (error) {
    output.textContent = `Input hoặc kết nối local không hợp lệ: ${error.message}`;
    output.classList.add("is-error");
  }
  if (form.dataset.kind !== "workflow" || output.classList.contains("is-error")) output.focus();
}

document.querySelectorAll(".simulator-form").forEach((form) => {
  form.addEventListener("submit", submitSimulation);
});

const workflowLab = document.querySelector("[data-workflow-lab]");
const WORKFLOW_TEXT = {
  vi: {
    statuses: {approved: "Path được duyệt", rejected: "Path bị từ chối", timed_out: "Path hết thời gian", incident: "Path dừng tại incident"},
    states: {entered: "đi vào", waiting: "đang chờ", completed: "hoàn tất", incident: "incident", ended: "kết thúc"},
    counter: (current, total) => `Bước ${current}/${total}`,
    idle: "Trace đã sẵn sàng. Dùng các nút điều khiển hoặc phím mũi tên để quan sát.",
    waiting: "Token dừng tại điểm chờ. Trong Camunda 7 thật, trạng thái này được lưu bền vững.",
    gateway: "Gateway đang lựa chọn path từ dữ liệu scenario do backend nhận.",
    incident: "Technical failure đã cạn retry và được trình bày như một incident mô phỏng.",
    ended: "Token đã đi đến End Event của outcome này.",
    active: "Token đang đi qua phần tử này trong trace cục bộ.",
  },
  en: {
    statuses: {approved: "Approved path", rejected: "Rejected path", timed_out: "Timed-out path", incident: "Path stopped at an incident"},
    states: {entered: "entered", waiting: "waiting", completed: "completed", incident: "incident", ended: "ended"},
    counter: (current, total) => `Step ${current}/${total}`,
    idle: "The trace is ready. Use the controls or arrow keys to inspect it.",
    waiting: "The token is paused at a wait state. A real Camunda 7 engine would persist this state.",
    gateway: "The gateway selects a path from scenario data received by the backend.",
    incident: "The technical failure exhausted its retries and is presented as a simulated incident.",
    ended: "The token reached the End Event for this outcome.",
    active: "The token is traversing this element in the local trace.",
  },
};

const WORKFLOW_LABELS = {
  vi: {
    start_request_submitted: "Gửi yêu cầu",
    user_task_manager_approval: "Quản lý phê duyệt",
    gateway_manager_decision: "Quản lý đồng ý?",
    gateway_finance_required: "Cần Finance?",
    user_task_finance_approval: "Finance phê duyệt",
    gateway_finance_decision: "Finance đồng ý?",
    task_notify_rejection: "Thông báo từ chối",
    event_wait_vendor: "Chờ vendor",
    timer_vendor_timeout: "Vendor quá hạn",
    task_notify_timeout: "Thông báo timeout",
    message_vendor_quote: "Nhận báo giá vendor",
    external_task_persist_decision: "Lưu quyết định",
    incident_persist_decision: "Incident khi lưu quyết định",
    task_notify_approval: "Thông báo phê duyệt",
    end_rejected: "Yêu cầu bị từ chối",
    end_timed_out: "Yêu cầu hết hạn",
    end_approved: "Yêu cầu được duyệt",
  },
  en: {},
};

let workflowTrace = [];
let workflowStatus = "approved";
let workflowIndex = -1;
let workflowTimer = null;

function currentWorkflowLocale() {
  return document.documentElement.lang === "en" ? "en" : "vi";
}

function workflowText() {
  return WORKFLOW_TEXT[currentWorkflowLocale()];
}

function workflowLabel(step) {
  return WORKFLOW_LABELS[currentWorkflowLocale()][step.element_id] || step.label;
}

function workflowDetail(step) {
  const text = workflowText();
  if (!step) return text.idle;
  if (step.state === "waiting") return text.waiting;
  if (step.state === "incident") return text.incident;
  if (step.state === "ended") return text.ended;
  if (step.element_type.includes("gateway")) return text.gateway;
  return text.active;
}

function workflowMotionReduced() {
  return document.body.dataset.lowEffects === "true" || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function stopWorkflowPlayback() {
  if (workflowTimer) window.clearInterval(workflowTimer);
  workflowTimer = null;
  if (!workflowLab) return;
  workflowLab.querySelector("[data-workflow-play]").disabled = false;
  workflowLab.querySelector("[data-workflow-pause]").disabled = true;
}

function updateWorkflowControls() {
  if (!workflowLab) return;
  workflowLab.querySelector("[data-workflow-step]").disabled = !workflowTrace.length || workflowIndex >= workflowTrace.length - 1;
  workflowLab.querySelector("[data-workflow-replay]").disabled = !workflowTrace.length;
}

function renderWorkflowStage(announceStep = false) {
  if (!workflowLab) return;
  const list = workflowLab.querySelector("[data-workflow-trace]");
  const detail = workflowLab.querySelector("[data-workflow-detail]");
  const counter = workflowLab.querySelector("[data-workflow-counter]");
  const status = workflowLab.querySelector("[data-workflow-status]");
  const text = workflowText();
  status.textContent = text.statuses[workflowStatus] || workflowStatus;
  list.replaceChildren();
  workflowTrace.forEach((step, index) => {
    const item = document.createElement("li");
    const normalizedType = step.element_type.replaceAll("_", "-");
    item.className = `workflow-token-step type-${normalizedType}`;
    item.dataset.traceState = step.state;
    if (index < workflowIndex) item.classList.add("is-past");
    if (index === workflowIndex) item.classList.add("is-active");
    if (index > workflowIndex) item.classList.add("is-future");

    const symbol = document.createElement("span");
    symbol.className = "workflow-token-symbol";
    symbol.setAttribute("aria-hidden", "true");
    const copy = document.createElement("span");
    copy.className = "workflow-token-copy";
    const label = document.createElement("strong");
    label.textContent = workflowLabel(step);
    const state = document.createElement("small");
    state.textContent = text.states[step.state] || step.state;
    copy.append(label, state);
    item.append(symbol, copy);
    list.append(item);
  });

  const activeStep = workflowTrace[workflowIndex];
  detail.textContent = workflowDetail(activeStep);
  counter.textContent = text.counter(Math.max(workflowIndex + 1, 0), workflowTrace.length);
  updateWorkflowControls();
  if (!activeStep) return;
  const activeNode = list.children[workflowIndex];
  activeNode?.scrollIntoView({
    behavior: workflowMotionReduced() ? "auto" : "smooth",
    block: "nearest",
    inline: "center",
  });
  if (announceStep) {
    announceWorkshop(`${workflowLabel(activeStep)} · ${text.states[activeStep.state]}`);
    document.dispatchEvent(new CustomEvent("cqa:simulation-step", {detail: {state: activeStep.state, elementType: activeStep.element_type}}));
  }
}

function stepWorkflow(direction = 1) {
  if (!workflowTrace.length) return;
  workflowIndex = Math.max(-1, Math.min(workflowIndex + direction, workflowTrace.length - 1));
  renderWorkflowStage(true);
  if (workflowIndex >= workflowTrace.length - 1) stopWorkflowPlayback();
}

function playWorkflow() {
  if (!workflowTrace.length || workflowTimer) return;
  if (workflowIndex >= workflowTrace.length - 1) workflowIndex = -1;
  stepWorkflow();
  if (workflowIndex >= workflowTrace.length - 1) return;
  workflowLab.querySelector("[data-workflow-play]").disabled = true;
  workflowLab.querySelector("[data-workflow-pause]").disabled = false;
  workflowTimer = window.setInterval(() => stepWorkflow(), 1050);
}

function replayWorkflow() {
  stopWorkflowPlayback();
  workflowIndex = -1;
  renderWorkflowStage();
  if (workflowMotionReduced()) stepWorkflow();
  else playWorkflow();
}

function prepareWorkflowStage(body) {
  if (!workflowLab || !Array.isArray(body.trace)) return;
  stopWorkflowPlayback();
  workflowTrace = body.trace;
  workflowStatus = body.status;
  workflowIndex = -1;
  const stage = workflowLab.querySelector("[data-workflow-stage]");
  stage.hidden = false;
  renderWorkflowStage();
  stage.querySelector("[data-workflow-viewport]").focus();
  if (workflowMotionReduced()) stepWorkflow();
  else playWorkflow();
}

if (workflowLab) {
  workflowLab.querySelector("[data-workflow-step]").addEventListener("click", () => stepWorkflow());
  workflowLab.querySelector("[data-workflow-play]").addEventListener("click", playWorkflow);
  workflowLab.querySelector("[data-workflow-pause]").addEventListener("click", stopWorkflowPlayback);
  workflowLab.querySelector("[data-workflow-replay]").addEventListener("click", replayWorkflow);
  workflowLab.querySelector("[data-workflow-viewport]").addEventListener("keydown", (event) => {
    if (event.key === "ArrowRight") { event.preventDefault(); stopWorkflowPlayback(); stepWorkflow(); }
    if (event.key === "ArrowLeft") { event.preventDefault(); stopWorkflowPlayback(); stepWorkflow(-1); }
    if (event.key === " ") { event.preventDefault(); if (workflowTimer) stopWorkflowPlayback(); else playWorkflow(); }
  });
  document.addEventListener("cqa:locale-change", () => {
    if (workflowTrace.length) renderWorkflowStage();
  });
  document.addEventListener("cqa:effects-mode-change", (event) => {
    if (event.detail.lowEffects) stopWorkflowPlayback();
  });
  updateWorkflowControls();
}

const workshopRoot = document.querySelector("[data-bpmn-workshop]");

const WORKSHOP_TEXT = {
  vi: {
    element_types: {
      "start-event": "Start Event",
      "end-event": "End Event",
      "user-task": "User Task",
      "service-task": "Service Task",
      "exclusive-gateway": "Exclusive Gateway",
      "parallel-gateway": "Parallel Gateway",
      "message-event": "Message Catch Event",
    },
    default_labels: {
      "start-event": "Bắt đầu process",
      "end-event": "Kết thúc process",
      "user-task": "Thực hiện công việc thủ công",
      "service-task": "Thực hiện công việc tự động",
      "exclusive-gateway": "Chọn một nhánh",
      "parallel-gateway": "Tách hoặc gộp song song",
      "message-event": "Chờ message",
    },
    node_label: "Tên hiển thị",
    lane_label: "Lane ID",
    move_up: "Đưa lên",
    move_down: "Đưa xuống",
    remove: "Xóa",
    node_count: (count) => `${count} node`,
    flow_count: (count) => `${count} flow`,
    empty_nodes: "Bản nháp chưa có node. Hãy chọn một ký hiệu ở bảng phía trên.",
    empty_flows: "Chưa có Sequence Flow.",
    source_target_same: "Node nguồn và node đích phải khác nhau.",
    duplicate_flow: "Sequence Flow này đã tồn tại.",
    flow_added: "Đã thêm Sequence Flow.",
    node_added: "Đã thêm node vào blueprint.",
    node_removed: "Đã xóa node và các flow liên quan.",
    draft_cleared: "Đã xóa bản nháp workshop.",
    example_loaded: "Đã nạp ví dụ Purchase Approval có hai nhánh.",
    validating: "Backend đang kiểm định blueprint local…",
    valid_title: "Blueprint đạt kiểm định",
    invalid_title: "Blueprint cần chỉnh sửa",
    score: "Điểm cấu trúc",
    scope: "Ranh giới kiểm định",
    related: "Liên quan",
    request_failed: "Không thể kiểm định blueprint",
    no_nodes_for_flow: "Cần ít nhất hai node trước khi tạo Sequence Flow.",
    condition: "Điều kiện",
    default_flow: "default",
  },
  en: {
    element_types: {
      "start-event": "Start Event",
      "end-event": "End Event",
      "user-task": "User Task",
      "service-task": "Service Task",
      "exclusive-gateway": "Exclusive Gateway",
      "parallel-gateway": "Parallel Gateway",
      "message-event": "Message Catch Event",
    },
    default_labels: {
      "start-event": "Start the process",
      "end-event": "End the process",
      "user-task": "Perform human work",
      "service-task": "Perform automated work",
      "exclusive-gateway": "Choose one path",
      "parallel-gateway": "Split or join parallel paths",
      "message-event": "Wait for a message",
    },
    node_label: "Display label",
    lane_label: "Lane ID",
    move_up: "Move up",
    move_down: "Move down",
    remove: "Remove",
    node_count: (count) => `${count} nodes`,
    flow_count: (count) => `${count} flows`,
    empty_nodes: "The draft has no nodes. Choose an element from the palette above.",
    empty_flows: "There are no Sequence Flows yet.",
    source_target_same: "Source and target nodes must be different.",
    duplicate_flow: "This Sequence Flow already exists.",
    flow_added: "Sequence Flow added.",
    node_added: "Node added to the blueprint.",
    node_removed: "Node and its related flows removed.",
    draft_cleared: "Workshop draft cleared.",
    example_loaded: "Loaded a two-outcome Purchase Approval example.",
    validating: "The backend is validating the local blueprint…",
    valid_title: "Blueprint passed validation",
    invalid_title: "Blueprint needs revision",
    score: "Structure score",
    scope: "Validation boundary",
    related: "Related",
    request_failed: "The blueprint could not be validated",
    no_nodes_for_flow: "Add at least two nodes before creating a Sequence Flow.",
    condition: "Condition",
    default_flow: "default",
  },
};

let workshopLocale = document.documentElement.lang === "en" ? "en" : "vi";
let workshopNodes = [];
let workshopFlows = [];
let workshopNodeSequence = 1;
let workshopFlowSequence = 1;

function workshopText() {
  return WORKSHOP_TEXT[workshopLocale];
}

function announceWorkshop(message) {
  const status = document.querySelector("[data-live-status]");
  if (status) status.textContent = message;
}

function nextWorkshopNodeId(elementType) {
  const prefix = elementType.replaceAll("-", "_");
  let candidate = `${prefix}_${workshopNodeSequence}`;
  workshopNodeSequence += 1;
  while (workshopNodes.some((node) => node.id === candidate)) {
    candidate = `${prefix}_${workshopNodeSequence}`;
    workshopNodeSequence += 1;
  }
  return candidate;
}

function createWorkshopButton(label, className, handler, disabled = false) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = className;
  button.textContent = label;
  button.disabled = disabled;
  button.addEventListener("click", handler);
  return button;
}

function renderWorkshopNodes() {
  const list = workshopRoot.querySelector("[data-workshop-nodes]");
  const count = workshopRoot.querySelector("[data-workshop-node-count]");
  const text = workshopText();
  list.replaceChildren();
  count.textContent = text.node_count(workshopNodes.length);
  if (!workshopNodes.length) {
    const empty = document.createElement("li");
    empty.className = "workshop-empty";
    empty.textContent = text.empty_nodes;
    list.append(empty);
    return;
  }

  workshopNodes.forEach((node, index) => {
    const item = document.createElement("li");
    item.className = "workshop-node";
    item.dataset.elementType = node.element_type;

    const identity = document.createElement("div");
    identity.className = "workshop-node-identity";
    const symbol = document.createElement("span");
    symbol.className = "workshop-node-symbol";
    symbol.setAttribute("aria-hidden", "true");
    const type = document.createElement("strong");
    type.textContent = text.element_types[node.element_type];
    const id = document.createElement("code");
    id.textContent = node.id;
    identity.append(symbol, type, id);

    const fields = document.createElement("div");
    fields.className = "workshop-node-fields";
    const label = document.createElement("label");
    const labelCaption = document.createElement("span");
    labelCaption.textContent = text.node_label;
    const labelInput = document.createElement("input");
    labelInput.value = node.label;
    labelInput.maxLength = 100;
    labelInput.required = true;
    labelInput.addEventListener("input", () => { node.label = labelInput.value; renderWorkshopFlows(); });
    label.append(labelCaption, labelInput);

    const lane = document.createElement("label");
    const laneCaption = document.createElement("span");
    laneCaption.textContent = text.lane_label;
    const laneInput = document.createElement("input");
    laneInput.value = node.lane;
    laneInput.maxLength = 40;
    laneInput.pattern = "[a-z][a-z0-9_-]*";
    laneInput.required = true;
    laneInput.addEventListener("input", () => { node.lane = laneInput.value; });
    lane.append(laneCaption, laneInput);
    fields.append(label, lane);

    const actions = document.createElement("div");
    actions.className = "workshop-node-actions";
    actions.append(
      createWorkshopButton("↑", "workshop-icon-button", () => moveWorkshopNode(index, -1), index === 0),
      createWorkshopButton("↓", "workshop-icon-button", () => moveWorkshopNode(index, 1), index === workshopNodes.length - 1),
      createWorkshopButton("×", "workshop-icon-button is-danger", () => removeWorkshopNode(node.id)),
    );
    actions.children[0].setAttribute("aria-label", `${text.move_up}: ${node.label}`);
    actions.children[1].setAttribute("aria-label", `${text.move_down}: ${node.label}`);
    actions.children[2].setAttribute("aria-label", `${text.remove}: ${node.label}`);
    item.append(identity, fields, actions);
    list.append(item);
  });
}

function workshopNodeOption(node) {
  const option = document.createElement("option");
  option.value = node.id;
  option.textContent = `${node.label} · ${node.id}`;
  return option;
}

function renderWorkshopFlowSelects() {
  const form = workshopRoot.querySelector("[data-workshop-flow-form]");
  const source = form.elements.namedItem("source_id");
  const target = form.elements.namedItem("target_id");
  const previousSource = source.value;
  const previousTarget = target.value;
  source.replaceChildren(...workshopNodes.map(workshopNodeOption));
  target.replaceChildren(...workshopNodes.map(workshopNodeOption));
  if (workshopNodes.some((node) => node.id === previousSource)) source.value = previousSource;
  if (workshopNodes.some((node) => node.id === previousTarget)) target.value = previousTarget;
  if (!target.value && workshopNodes.length > 1) target.value = workshopNodes[1].id;
  form.querySelector("button[type='submit']").disabled = workshopNodes.length < 2;
}

function renderWorkshopFlows() {
  const list = workshopRoot.querySelector("[data-workshop-flows]");
  const count = workshopRoot.querySelector("[data-workshop-flow-count]");
  const text = workshopText();
  list.replaceChildren();
  count.textContent = text.flow_count(workshopFlows.length);
  if (!workshopFlows.length) {
    const empty = document.createElement("li");
    empty.className = "workshop-empty";
    empty.textContent = text.empty_flows;
    list.append(empty);
    renderWorkshopFlowSelects();
    return;
  }

  const labels = Object.fromEntries(workshopNodes.map((node) => [node.id, node.label]));
  workshopFlows.forEach((flow) => {
    const item = document.createElement("li");
    const path = document.createElement("span");
    path.className = "workshop-flow-path";
    path.textContent = `${labels[flow.source_id] || flow.source_id} → ${labels[flow.target_id] || flow.target_id}`;
    const metadata = document.createElement("small");
    const details = [];
    if (flow.condition) details.push(`${text.condition}: ${flow.condition}`);
    if (flow.is_default) details.push(text.default_flow);
    metadata.textContent = details.join(" · ");
    const remove = createWorkshopButton("×", "workshop-icon-button is-danger", () => {
      workshopFlows = workshopFlows.filter((itemFlow) => itemFlow.id !== flow.id);
      renderWorkshopFlows();
    });
    remove.setAttribute("aria-label", `${text.remove}: ${path.textContent}`);
    item.append(path, metadata, remove);
    list.append(item);
  });
  renderWorkshopFlowSelects();
}

function renderWorkshop() {
  renderWorkshopNodes();
  renderWorkshopFlows();
}

function addWorkshopNode(elementType) {
  const text = workshopText();
  workshopNodes.push({
    id: nextWorkshopNodeId(elementType),
    element_type: elementType,
    label: text.default_labels[elementType],
    lane: "main",
  });
  renderWorkshop();
  announceWorkshop(text.node_added);
}

function moveWorkshopNode(index, direction) {
  const nextIndex = index + direction;
  if (nextIndex < 0 || nextIndex >= workshopNodes.length) return;
  [workshopNodes[index], workshopNodes[nextIndex]] = [workshopNodes[nextIndex], workshopNodes[index]];
  renderWorkshopNodes();
}

function removeWorkshopNode(nodeId) {
  workshopNodes = workshopNodes.filter((node) => node.id !== nodeId);
  workshopFlows = workshopFlows.filter((flow) => flow.source_id !== nodeId && flow.target_id !== nodeId);
  renderWorkshop();
  announceWorkshop(workshopText().node_removed);
}

function addWorkshopFlow(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const text = workshopText();
  if (workshopNodes.length < 2) {
    announceWorkshop(text.no_nodes_for_flow);
    return;
  }
  const sourceId = form.elements.namedItem("source_id").value;
  const targetId = form.elements.namedItem("target_id").value;
  if (sourceId === targetId) {
    announceWorkshop(text.source_target_same);
    return;
  }
  if (workshopFlows.some((flow) => flow.source_id === sourceId && flow.target_id === targetId)) {
    announceWorkshop(text.duplicate_flow);
    return;
  }
  workshopFlows.push({
    id: `flow_${workshopFlowSequence}`,
    source_id: sourceId,
    target_id: targetId,
    condition: form.elements.namedItem("condition").value.trim(),
    is_default: form.elements.namedItem("is_default").checked,
  });
  workshopFlowSequence += 1;
  form.elements.namedItem("condition").value = "";
  form.elements.namedItem("is_default").checked = false;
  renderWorkshopFlows();
  announceWorkshop(text.flow_added);
}

function loadWorkshopExample() {
  const isEnglish = workshopLocale === "en";
  workshopNodes = [
    {id: "start_1", element_type: "start-event", label: isEnglish ? "Request submitted" : "Gửi yêu cầu", lane: "requester"},
    {id: "review_1", element_type: "user-task", label: isEnglish ? "Manager review" : "Quản lý thẩm định", lane: "manager"},
    {id: "decision_1", element_type: "exclusive-gateway", label: isEnglish ? "Approved?" : "Được duyệt?", lane: "manager"},
    {id: "record_1", element_type: "service-task", label: isEnglish ? "Record approval" : "Ghi nhận phê duyệt", lane: "system"},
    {id: "approved_end", element_type: "end-event", label: isEnglish ? "Approved" : "Đã duyệt", lane: "system"},
    {id: "rejected_end", element_type: "end-event", label: isEnglish ? "Rejected" : "Từ chối", lane: "manager"},
  ];
  workshopFlows = [
    {id: "flow_1", source_id: "start_1", target_id: "review_1", condition: "", is_default: false},
    {id: "flow_2", source_id: "review_1", target_id: "decision_1", condition: "", is_default: false},
    {id: "flow_3", source_id: "decision_1", target_id: "record_1", condition: "approved == true", is_default: false},
    {id: "flow_4", source_id: "record_1", target_id: "approved_end", condition: "", is_default: false},
    {id: "flow_5", source_id: "decision_1", target_id: "rejected_end", condition: "approved == false", is_default: false},
  ];
  workshopNodeSequence = 7;
  workshopFlowSequence = 6;
  workshopRoot.querySelector("[data-workshop-result]").hidden = true;
  renderWorkshop();
  announceWorkshop(workshopText().example_loaded);
}

function clearWorkshop() {
  workshopNodes = [];
  workshopFlows = [];
  workshopRoot.querySelector("[data-workshop-result]").hidden = true;
  renderWorkshop();
  announceWorkshop(workshopText().draft_cleared);
}

function renderWorkshopResult(body) {
  const result = workshopRoot.querySelector("[data-workshop-result]");
  const text = workshopText();
  result.replaceChildren();
  result.hidden = false;
  result.classList.toggle("is-valid", body.valid);
  result.classList.toggle("is-invalid", !body.valid);
  const heading = document.createElement("h3");
  heading.textContent = body.valid ? text.valid_title : text.invalid_title;
  const score = document.createElement("strong");
  score.className = "workshop-score";
  score.textContent = `${text.score}: ${body.score}/100`;
  const checks = document.createElement("ul");
  checks.className = "workshop-check-list";
  body.checks.forEach((check) => {
    const item = document.createElement("li");
    item.className = check.passed ? "is-pass" : "is-fail";
    const marker = document.createElement("span");
    marker.setAttribute("aria-hidden", "true");
    marker.textContent = check.passed ? "✓" : "!";
    const message = document.createElement("span");
    message.textContent = check.message;
    item.append(marker, message);
    if (check.related_ids.length) {
      const related = document.createElement("small");
      related.textContent = `${text.related}: ${check.related_ids.join(", ")}`;
      item.append(related);
    }
    checks.append(item);
  });
  const scope = document.createElement("p");
  scope.className = "workshop-scope";
  scope.textContent = `${text.scope}: ${body.supported_scope}`;
  result.append(heading, score, checks, scope);
  result.focus();
}

async function validateWorkshop() {
  const button = workshopRoot.querySelector("[data-workshop-validate]");
  const result = workshopRoot.querySelector("[data-workshop-result]");
  const text = workshopText();
  button.disabled = true;
  result.hidden = false;
  result.className = "workshop-result";
  result.textContent = text.validating;
  try {
    const response = await fetch("/api/simulation/bpmn/workshop/validate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({locale: workshopLocale, nodes: workshopNodes, flows: workshopFlows}),
    });
    const body = await response.json();
    if (!response.ok) throw new Error(body.error?.message || `HTTP ${response.status}`);
    renderWorkshopResult(body);
  } catch (error) {
    result.classList.add("is-invalid");
    result.textContent = `${text.request_failed}: ${error.message}`;
    result.focus();
  } finally {
    button.disabled = false;
  }
}

if (workshopRoot) {
  workshopRoot.querySelectorAll("[data-workshop-add]").forEach((button) => {
    button.addEventListener("click", () => addWorkshopNode(button.dataset.workshopAdd));
  });
  workshopRoot.querySelector("[data-workshop-flow-form]").addEventListener("submit", addWorkshopFlow);
  workshopRoot.querySelector("[data-workshop-example]").addEventListener("click", loadWorkshopExample);
  workshopRoot.querySelector("[data-workshop-clear]").addEventListener("click", clearWorkshop);
  workshopRoot.querySelector("[data-workshop-validate]").addEventListener("click", validateWorkshop);
  document.addEventListener("cqa:locale-change", (event) => {
    workshopLocale = event.detail.locale === "en" ? "en" : "vi";
    renderWorkshop();
  });
  loadWorkshopExample();
}
