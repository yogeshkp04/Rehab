import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
import {
  getAuth,
  createUserWithEmailAndPassword,
} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js";
import {
  getFirestore,
  doc,
  setDoc,
  getDoc
} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-firestore.js";

// Firebase config
const firebaseConfig = {
  apiKey: "AIzaSyAv1-ghf9UAO80pP5S9tDymor0Fzz2tHao",
  authDomain: "login-f84d5.firebaseapp.com",
  projectId: "login-f84d5",
  storageBucket: "login-f84d5.appspot.com", // fixed small typo
  messagingSenderId: "195370190149",
  appId: "1:195370190149:web:c71fc2cd459b799e156a2c",
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const db = getFirestore(app);


// Wait for DOM to load
document.addEventListener("DOMContentLoaded", () => {
  const patientForm = document.getElementById("patientForm");
  const fileUpload = document.getElementById("fileUpload");
  const profileImage = document.getElementById("profileImage");

  // Preview profile image
  fileUpload.onchange = function () {
    profileImage.src = URL.createObjectURL(fileUpload.files[0]);
  };

  // Handle form submission
  patientForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const name = document.getElementById("name").value;
    const age = document.getElementById("age").value;
    const number = document.getElementById("number").value;
    const email = document.getElementById("mail").value;
    const password = document.getElementById("password").value;
    const image = fileUpload.files[0] ? fileUpload.files[0].name : "";

    // Get gender (radio)
    const gender = document.getElementById("male").checked
      ? "Male"
      : document.getElementById("female").checked
      ? "Female"
      : "";

    try {
      // Register user in Firebase Auth
      const userCredential = await createUserWithEmailAndPassword(
        auth,
        email,
        password
      );
      const user = userCredential.user;
      const uid = user.uid;

      // Save user data to Firestore with uid as document ID
      const docRef = doc(db, "patients", uid);
      await setDoc(docRef, {
        uid,
        name,
        age,
        number,
        email,
        gender,
        image,
      });

      alert("Patient registered successfully!");
      patientForm.reset();
      profileImage.src = "../static/images/Default_pic.jpg"; // reset image preview
    } catch (error) {
      console.error("Error:", error.message);
      alert("Error: " + error.message);
    }
  });
}); 