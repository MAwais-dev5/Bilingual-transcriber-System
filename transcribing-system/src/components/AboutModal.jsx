import React from 'react';
import KaranPhoto from '../assets/Karan.jpg';
import AwaisPhoto from '../assets/Awais.jpg';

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
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-40">
      <div className="bg-white rounded-lg shadow-lg p-8 w-full max-w-2xl relative">
        <button
          className="absolute top-3 right-3 text-gray-400 hover:text-gray-700 text-2xl"
          onClick={onClose}
          aria-label="Close"
        >
          &times;
        </button>
        <h2 className="text-2xl font-bold mb-2 text-center">About This Project</h2>
        <p className="text-center text-gray-600 mb-6">
          <span className="font-semibold">Bilingual Transcription System</span> <br />
          Developed for the <span className="font-semibold">National Assembly of Pakistan</span> <br />
          <span className="text-sm">Summer Internship 2025</span>
        </p>
        <div className="flex flex-col md:flex-row justify-center items-center gap-8 mb-6">
          {developers.map((dev) => (
            <div key={dev.email} className="flex flex-col items-center">
              <img
                src={dev.photo}
                alt={dev.name}
                className="w-24 h-24 rounded-full object-cover border-2 border-primary-500 mb-2"
              />
              <div className="text-center">
                <div className="font-semibold text-lg">{dev.name}</div>
                <div className="text-sm text-gray-500 mb-1">{dev.university}</div>
                <a href={`mailto:${dev.email}`} className="text-blue-600 text-xs block mb-1">
                  {dev.email}
                </a>
                <a
                  href={dev.linkedin}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 text-xs underline"
                >
                  LinkedIn
                </a>
              </div>
            </div>
          ))}
        </div>
        <div className="mb-4 text-center">
          <div className="font-semibold">Project Duration:</div>
          <div className="text-sm text-gray-600">June 2025 – July 2025 (1 month)</div>
        </div>
        <div className="mb-2 text-center">
          <div className="font-semibold">Technologies Used:</div>
          <div className="text-sm text-gray-600">
            Python (Flask), React.js, OpenAI Whisper, Googletrans, Tailwind CSS, Vite, and more
          </div>
        </div>
      </div>
    </div>
  );
}
