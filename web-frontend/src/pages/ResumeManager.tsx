import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FileText, Plus, Edit, Trash2, Download, Upload, Copy, CheckCircle } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { SectionCard, FormField } from '../components/UI';

const pageVariants = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35 } },
};

export default function ResumeManager() {
  const {
    // resume: currentResume,
    resumes,
    currentResumeId,
    loadResumes,
    createResume,
    selectResume,
    updateCurrentResume,
    deleteResume,
    duplicateResume,
  } = useAppStore();

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newResumeName, setNewResumeName] = useState('');
  const [copiedId, setCopiedId] = useState<string | null>(null);

  useEffect(() => {
    loadResumes();
  }, [loadResumes]);

  const handleCreateResume = () => {
    if (!newResumeName.trim()) return;
    createResume(newResumeName.trim());
    setShowCreateModal(false);
    setNewResumeName('');
  };

  const handleSelectResume = (resume: any) => {
    selectResume(resume.id);
  };

  const handleUpdateCurrent = () => {
    updateCurrentResume();
  };

  const handleDeleteResume = (id: string) => {
    if (resumes.length <= 1) {
      alert('Cannot delete the last resume. Create a new one first.');
      return;
    }
    deleteResume(id);
  };

  const handleDuplicateResume = (id: string) => {
    duplicateResume(id);
  };

  const exportResume = (resume: any) => {
    const dataStr = JSON.stringify(resume, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${resume.name.replace(/[^a-z0-9]/gi, '_')}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const exportAllResumes = () => {
    const dataStr = JSON.stringify(resumes, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `resumeforge_resumes_backup_${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const importResumes = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const imported = JSON.parse(e.target?.result as string);
        let updatedResumes = [...resumes];

        if (Array.isArray(imported)) {
          // Importing multiple resumes
          const newResumes = imported.map(r => ({
            ...r,
            id: r.id || crypto.randomUUID(),
            createdAt: r.createdAt || new Date().toISOString(),
            updatedAt: r.updatedAt || new Date().toISOString(),
          }));
          updatedResumes = [...updatedResumes, ...newResumes];
        } else {
          // Importing single resume
          const newResume = {
            ...imported,
            id: imported.id || crypto.randomUUID(),
            createdAt: imported.createdAt || new Date().toISOString(),
            updatedAt: imported.updatedAt || new Date().toISOString(),
          };
          updatedResumes.push(newResume);
        }

        // Update localStorage directly
        localStorage.setItem('resumeforge-resumes', JSON.stringify(updatedResumes));
        loadResumes(); // Reload from storage
        alert('Resumes imported successfully!');
      } catch (error) {
        alert('Failed to import resumes. Please check the file format.');
        console.error('Import error:', error);
      }
    };
    reader.readAsText(file);
    event.target.value = '';
  };

  const copyResumeId = (id: string) => {
    navigator.clipboard.writeText(id);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  return (
    <motion.div
      variants={pageVariants}
      initial="initial"
      animate="animate"
      className="max-w-6xl mx-auto space-y-6"
    >
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            <FileText className="inline-block w-8 h-8 mr-3" />
            Resume Manager
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Manage multiple resume profiles for different job applications
          </p>
        </div>

        <div className="flex space-x-3">
          <button
            onClick={() => setShowCreateModal(true)}
            className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <Plus className="w-4 h-4" />
            <span>New Resume</span>
          </button>

          <button
            onClick={exportAllResumes}
            className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
          >
            <Download className="w-4 h-4" />
            <span>Export All</span>
          </button>

          <label className="flex items-center space-x-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 cursor-pointer">
            <Upload className="w-4 h-4" />
            <span>Import</span>
            <input
              type="file"
              accept=".json"
              onChange={importResumes}
              className="hidden"
            />
          </label>
        </div>
      </div>

      {/* Resume List */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {resumes.map((resume) => (
          <motion.div
            key={resume.id}
            layout
            className={`p-4 border rounded-lg cursor-pointer transition-all ${
              currentResumeId === resume.id
                ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
            }`}
            onClick={() => handleSelectResume(resume)}
          >
            <div className="flex justify-between items-start mb-3">
              <div className="flex-1">
                <h3 className="font-semibold text-gray-900 dark:text-white truncate">
                  {resume.name}
                </h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  {resume.personalInfo.name || 'No name set'}
                </p>
              </div>

              <div className="flex space-x-1 ml-2">
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDuplicateResume(resume.id);
                  }}
                  className="p-1 text-gray-400 hover:text-blue-600"
                  title="Duplicate"
                >
                  <Copy className="w-4 h-4" />
                </button>

                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    exportResume(resume);
                  }}
                  className="p-1 text-gray-400 hover:text-green-600"
                  title="Export"
                >
                  <Download className="w-4 h-4" />
                </button>

                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDeleteResume(resume.id);
                  }}
                  className="p-1 text-gray-400 hover:text-red-600"
                  title="Delete"
                  disabled={resumes.length <= 1}
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="space-y-1 text-sm text-gray-600 dark:text-gray-400">
              <div className="flex justify-between">
                <span>Experience:</span>
                <span>{resume.experience.length}</span>
              </div>
              <div className="flex justify-between">
                <span>Education:</span>
                <span>{resume.education.length}</span>
              </div>
              <div className="flex justify-between">
                <span>Projects:</span>
                <span>{resume.projects.length}</span>
              </div>
            </div>

            <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
              <div className="flex justify-between items-center text-xs text-gray-500">
                <span>Updated {new Date(resume.updatedAt).toLocaleDateString()}</span>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    copyResumeId(resume.id);
                  }}
                  className="text-gray-400 hover:text-gray-600"
                  title="Copy ID"
                >
                  {copiedId === resume.id ? (
                    <CheckCircle className="w-3 h-3 text-green-500" />
                  ) : (
                    <span className="text-xs">ID</span>
                  )}
                </button>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Current Resume Actions */}
      {currentResumeId && (
        <SectionCard title="Current Resume Actions" icon={<Edit className="w-5 h-5" />}>
          <div className="flex flex-wrap gap-3">
            <button
              onClick={handleUpdateCurrent}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Edit className="w-4 h-4" />
              <span>Save Changes</span>
            </button>

            <button
              onClick={() => {
                const resume = resumes.find(r => r.id === currentResumeId);
                if (resume) exportResume(resume);
              }}
              className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
            >
              <Download className="w-4 h-4" />
              <span>Export Current</span>
            </button>
          </div>
        </SectionCard>
      )}

      {/* Create Resume Modal */}
      <AnimatePresence>
        {showCreateModal && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
            onClick={() => setShowCreateModal(false)}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-xl max-w-md w-full mx-4"
              onClick={(e) => e.stopPropagation()}
            >
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                Create New Resume
              </h3>

              <FormField label="Resume Name">
                <input
                  type="text"
                  value={newResumeName}
                  onChange={(e) => setNewResumeName(e.target.value)}
                  placeholder="e.g., Software Engineer Resume"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
                  onKeyPress={(e) => e.key === 'Enter' && handleCreateResume()}
                />
              </FormField>

              <div className="flex justify-end space-x-3 mt-6">
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200"
                >
                  Cancel
                </button>
                <button
                  onClick={handleCreateResume}
                  disabled={!newResumeName.trim()}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Create
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}