import React from 'react';
import KaranPhoto from '../assets/Karan.jpg';
import AwaisPhoto from '../assets/Awais.jpg';

// Placeholder photos for demonstration - replace with your actual photo imports in your project
// const KaranPhoto = "../assets/Karan.jpg";
// const AwaisPhoto = "../assets/Awais.jpg";

const developers = [
  {
    name: 'Karan Kumar',
    designation: 'Full Stack AI Developer',
    university: 'Sukkur IBA University',
    email: 'karankumar.bscsf22@iba-suk.edu.pk',
    linkedin: 'https://www.linkedin.com/in/karantejwani/',
    photo: KaranPhoto,
  },
  {
    name: 'Muhammad Awais',
    designation: 'AI Developer',
    university: 'Sukkur IBA University',
    email: 'muhammadawais.bscsf22@iba0suk.edu.pk',
    linkedin: 'https://www.linkedin.com/in/m-awais-bhan-b91b911a2/',
    photo: AwaisPhoto,
  },
];

export default function AboutModal({ open, onClose }) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50 backdrop-blur-sm p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-4xl h-fit max-h-[90vh] overflow-auto">
        
        {/* Header */}
        <div className="relative bg-gradient-to-r from-blue-50 to-purple-50 border-b border-blue-100 p-6 rounded-t-2xl">
          <button
            className="absolute top-4 right-4 w-8 h-8 flex items-center justify-center hover:bg-gray-100 rounded-full transition-all duration-200 text-xl text-gray-500 hover:text-gray-700"
            onClick={onClose}
            aria-label="Close"
          >
            ×
          </button>
          
          <div className="text-center">
            <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
              <span className="text-2xl">🚀</span>
            </div>
            <h1 className="text-2xl font-bold mb-2 text-gray-800">Bilingual Transcription System</h1>
            <p className="text-gray-600">National Assembly of Pakistan • Summer Internship 2025</p>
          </div>
        </div>

        {/* Main Content */}
        <div className="p-6">
          
          {/* Developers Section */}
          <div className="mb-8">
            <h2 className="text-xl font-bold text-gray-800 text-center mb-6">
              Meet the Developers
            </h2>
            
            <div className="grid md:grid-cols-2 gap-6 max-w-3xl mx-auto">
              {developers.map((dev, index) => (
                <div key={dev.email} className="bg-gradient-to-br from-gray-50 to-white border border-gray-200 rounded-xl p-6 hover:shadow-lg transition-all duration-300">
                  
                  {/* Profile Photo */}
                  <div className="text-center mb-4">
                    <div className="w-24 h-24 mx-auto rounded-full p-1 bg-gradient-to-r from-blue-500 to-purple-500 shadow-lg">
                      <img
                        src={dev.photo}
                        alt={dev.name}
                        className="w-full h-full object-cover rounded-full border-2 border-white"
                      />
                    </div>
                  </div>
                  
                  {/* Developer Info */}
                  <div className="text-center space-y-3">
                    <h3 className="text-lg font-bold text-gray-800">{dev.name}</h3>
                    <div className="bg-blue-50 border border-blue-100 rounded-lg px-3 py-1 mx-2">
                      <p className="text-blue-600 font-medium text-sm">{dev.designation}</p>
                    </div>
                    <p className="text-gray-600 text-sm flex items-center justify-center">
                      <span className="mr-2">🎓</span>
                      {dev.university}
                    </p>
                    
                    {/* Contact Links */}
                    <div className="flex justify-center space-x-3 pt-2">
                      <a 
                        href={`mailto:${dev.email}`} 
                        className="bg-blue-100 hover:bg-blue-200 text-blue-700 px-4 py-2 rounded-lg text-sm font-medium transition-colors duration-200 flex items-center"
                      >
                        <span className="mr-2">📧</span>
                        Email
                      </a>
                      <a
                        href={dev.linkedin}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="bg-purple-100 hover:bg-purple-200 text-purple-700 px-4 py-2 rounded-lg text-sm font-medium transition-colors duration-200 flex items-center"
                      >
                        <span className="mr-2">💼</span>
                        LinkedIn
                      </a>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Project Information */}
          <div className="grid md:grid-cols-3 gap-4 mb-6">
            
            {/* Duration */}
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 text-center">
              <div className="text-2xl mb-2">⏱️</div>
              <h3 className="font-semibold text-gray-800 mb-1">Duration</h3>
              <p className="text-green-700 font-medium">June - July 2025</p>
              <p className="text-green-600 text-sm">1 Month</p>
            </div>

            {/* Status */}
            <div className="bg-purple-50 border border-purple-200 rounded-lg p-4 text-center">
              <div className="text-2xl mb-2">🏆</div>
              <h3 className="font-semibold text-gray-800 mb-1">Status</h3>
              <p className="text-purple-700 font-medium">Deployed</p>
              <p className="text-purple-600 text-sm">Production Ready</p>
            </div>

            {/* Technologies */}
            <div className="bg-orange-50 border border-orange-200 rounded-lg p-4 text-center">
              <div className="text-2xl mb-2">⚡</div>
              <h3 className="font-semibold text-gray-800 mb-1">Tech Stack</h3>
              <p className="text-orange-700 font-medium">Frontend: React.js (Vite + Tailwind CSS)</p>
              <p className="text-orange-700 font-medium">Backend: Python (Flask)</p>
              <p className="text-orange-700 font-medium">AI/ML: OpenAI Whisper</p>
              <p className="text-orange-700 font-medium">Translation: Googletrans</p>
            </div>

          </div>

          {/* Technologies List */}
          <div className="text-center mb-6">
            <h3 className="font-semibold text-gray-800 mb-3">Technologies Used</h3>
            <div className="flex flex-wrap justify-center gap-2">
              {['React.js',
                'Vite',
                'Tailwind CSS',
                'Python',
                'Flask',
                'OpenAI Whisper',
                'Googletrans',
                'REST API',
                'Axios',
                'useEffect/useState',
                'Git',
                'Figma'].map((tech, index) => (
                <span 
                  key={index}
                  className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded-full border hover:bg-blue-50 hover:text-blue-700 transition-colors duration-200"
                >
                  {tech}
                </span>
              ))}
            </div>
          </div>

          {/* Footer */}
          <div className="text-center pt-4 border-t border-gray-200">
            <p className="text-gray-600">
              Built with passion and dedication during our summer internship
            </p>
            <p className="text-gray-500 text-sm mt-1">
              Empowering bilingual communication for government proceedings.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}