import React from 'react';
import KaranPhoto from '../assets/Karan.jpg';
import AwaisPhoto from '../assets/Awais.jpg';

// Placeholder photos for demonstration - replace with your actual photo imports in your project
// const KaranPhoto = "../assets/Karan.jpg";
// const AwaisPhoto = "../assets/Awais.jpg";

const developers = [
  {
    name: 'Karan Kumar',
    university: 'Sukkur IBA University',
    email: 'karankumar.bscsf22@iba-suk.edu.pk',
    linkedin: 'https://www.linkedin.com/in/karantejwani/',
    photo: KaranPhoto,
  },
  {
    name: 'Muhammad Awais',
    university: 'Sukkur IBA University',
    email: 'muhammadawais.bscsf22@iba0suk.edu.pk',
    linkedin: 'https://www.linkedin.com/in/m-awais-bhan-b91b911a2/',
    photo: AwaisPhoto,
  },
];

export default function AboutModal({ open, onClose }) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50 backdrop-blur-sm p-4 overflow-hidden">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto relative transform transition-all duration-300 scale-100 animate-fade-in">
        {/* Decorative header background */}
        <div className="absolute top-0 left-0 w-full h-24 bg-gradient-to-br from-blue-500 via-purple-500 to-indigo-600 opacity-5"></div>
        <div className="absolute bottom-0 left-0 w-24 h-24 bg-gradient-to-tr from-green-400 to-blue-400 rounded-full opacity-3 -ml-12 -mb-12"></div>
        
        <div className="relative p-6">
          {/* Close button */}
          <button
            className="absolute top-4 right-4 w-8 h-8 flex items-center justify-center text-gray-400 hover:text-gray-700 hover:bg-gray-50 rounded-full transition-all duration-200 text-xl font-light z-10"
            onClick={onClose}
            aria-label="Close"
          >
            ×
          </button>

          {/* Header */}
          <div className="text-center mb-6">
            <div className="inline-flex items-center justify-center w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full mb-3 shadow-lg">
              <span className="text-white text-lg font-bold">🚀</span>
            </div>
            <h2 className="text-2xl font-bold bg-gradient-to-r from-gray-800 to-gray-600 bg-clip-text text-transparent mb-2">
              About This Project
            </h2>
            <div className="space-y-1">
              <p className="text-lg font-semibold text-gray-800">Bilingual Transcription System</p>
              <p className="text-base text-gray-600">
                Developed for the <span className="font-semibold text-blue-600">National Assembly of Pakistan</span>
              </p>
              <div className="inline-flex items-center px-3 py-1 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-full mt-2">
                <span className="text-sm font-medium text-blue-700">Summer Internship 2025</span>
              </div>
            </div>
          </div>

          {/* Developers section */}
          <div className="mb-6">
            <h3 className="text-base font-semibold text-gray-800 text-center mb-4 flex items-center justify-center">
              <span className="mr-2">👨‍💻</span>
              Meet the Developers
            </h3>
            <div className="flex flex-col md:flex-row justify-center items-center gap-6">
              {developers.map((dev, index) => (
                <div key={dev.email} className="group">
                  <div className="flex flex-col items-center p-4 rounded-xl bg-gradient-to-br from-gray-50 to-white border border-gray-100 hover:border-gray-200 hover:shadow-lg transition-all duration-300 hover:-translate-y-1">
                    {/* Photo with enhanced styling */}
                    {/* Photo with enhanced gradient border styling */}
                    <div className="relative mb-3">
                      <div className="w-24 h-24 rounded-full p-[2px] bg-gradient-to-r from-blue-400 to-purple-500 shadow-lg transition-transform transform group-hover:scale-105">
                        <img
                          src={dev.photo}
                          alt={dev.name}
                          className="w-full h-full object-cover rounded-full border-2 border-white"
                        />
                      </div>
                    </div>

                    
                    {/* Developer info */}
                    <div className="text-center space-y-1">
                      <h4 className="font-bold text-base text-gray-800">{dev.name}</h4>
                      <div className="flex items-center justify-center text-xs text-gray-500">
                        <span className="mr-1">🎓</span>
                        {dev.university}
                      </div>
                      
                      {/* Contact links */}
                      <div className="flex space-x-2 pt-2">
                        <a 
                          href={`mailto:${dev.email}`} 
                          className="text-blue-600 hover:text-blue-700 text-xs bg-blue-50 hover:bg-blue-100 px-2 py-1 rounded-full transition-colors duration-200 inline-flex items-center justify-center"
                        >
                          <span className="mr-1">📧</span>
                          Email
                        </a>
                        <a
                          href={dev.linkedin}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-600 hover:text-blue-700 text-xs bg-blue-50 hover:bg-blue-100 px-2 py-1 rounded-full transition-colors duration-200 inline-flex items-center justify-center"
                        >
                          <span className="mr-1">💼</span>
                          LinkedIn
                        </a>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Project details */}
          <div className="grid md:grid-cols-2 gap-6 mb-6">
            {/* Duration */}
            <div className="bg-gradient-to-br from-green-50 to-emerald-50 border border-green-100 rounded-xl p-4 text-center">
              <div className="flex items-center justify-center mb-2">
                <span className="text-2xl mr-2">⏱️</span>
                <span className="font-semibold text-gray-800">Project Duration</span>
              </div>
              <div className="text-green-700 font-medium">June 2025 – July 2025</div>
              <div className="text-sm text-green-600">(1 month intensive)</div>
            </div>

            {/* Achievement */}
            <div className="bg-gradient-to-br from-purple-50 to-indigo-50 border border-purple-100 rounded-xl p-4 text-center">
              <div className="flex items-center justify-center mb-2">
                <span className="text-2xl mr-2">🏆</span>
                <span className="font-semibold text-gray-800">Achievement</span>
              </div>
              <div className="text-purple-700 font-medium">Successfully Deployed</div>
              <div className="text-sm text-purple-600">Production Ready System</div>
            </div>
          </div>

          {/* Technologies */}
          <div className="text-center">
            <div className="flex items-center justify-center mb-4">
              <span className="text-xl mr-2">⚡</span>
              <span className="font-semibold text-gray-800">Technologies Used</span>
            </div>
            <div className="flex flex-wrap justify-center gap-2">
              {['Python (Flask)', 'React.js', 'OpenAI Whisper', 'Googletrans', 'Tailwind CSS', 'Vite'].map((tech, index) => (
                <span 
                  key={index}
                  className="px-3 py-1 bg-gradient-to-r from-gray-100 to-gray-200 text-gray-700 text-sm rounded-full border border-gray-200 hover:from-blue-100 hover:to-blue-200 hover:text-blue-700 transition-all duration-200 hover:scale-105"
                >
                  {tech}
                </span>
              ))}
              <span className="px-3 py-1 bg-gradient-to-r from-orange-100 to-orange-200 text-orange-700 text-sm rounded-full border border-orange-200">
                + more
              </span>
            </div>
          </div>

          {/* Footer */}
          <div className="mt-8 pt-6 border-t border-gray-200 text-center">
            <p className="text-sm text-gray-600">
              Built with <span className="text-red-500">❤️</span> and dedication during our internship
            </p>
            <p className="text-xs text-gray-500 mt-1">
              Empowering bilingual communication for government proceedings
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}