import React from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { Dashboard } from "./pages/Dashboard";
import { SyllabusExplorer } from "./pages/SyllabusExplorer";
import { TopicView } from "./pages/TopicView";
import { CpuSchedulingLab } from "./pages/CpuSchedulingLab";
import { MemoryAllocationLab } from "./pages/MemoryAllocationLab";
import { PageReplacementLab } from "./pages/PageReplacementLab";
import { DeadlockLab } from "./pages/DeadlockLab";
import { DiskSchedulingLab } from "./pages/DiskSchedulingLab";
import { SynchronizationLab } from "./pages/SynchronizationLab";
import { LinuxLab } from "./pages/LinuxLab";
import { ExamPractice } from "./pages/ExamPractice";
import { CompareWorkbench } from "./pages/CompareWorkbench";

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="syllabus" element={<SyllabusExplorer />} />
          <Route path="syllabus/:topicId" element={<TopicView />} />
          <Route path="labs/cpu-scheduling" element={<CpuSchedulingLab />} />
          <Route path="labs/memory-allocation" element={<MemoryAllocationLab />} />
          <Route path="labs/page-replacement" element={<PageReplacementLab />} />
          <Route path="labs/deadlock" element={<DeadlockLab />} />
          <Route path="labs/disk" element={<DiskSchedulingLab />} />
          <Route path="labs/disk-scheduling" element={<DiskSchedulingLab />} />
          <Route path="labs/synchronization" element={<SynchronizationLab />} />
          <Route path="labs/linux" element={<LinuxLab />} />
          <Route path="practice" element={<ExamPractice />} />
          <Route path="compare" element={<CompareWorkbench />} />
          <Route path="*" element={<Dashboard />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};
