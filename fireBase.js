  import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
  import { getAuth, createUserWithEmailAndPassword } from "https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js";
  import { getFirestore, collection , addDoc} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-firestore.js";

  const firebaseConfig = {
    apiKey: "AIzaSyAv1-ghf9UAO80pP5S9tDymor0Fzz2tHao",
    authDomain: "login-f84d5.firebaseapp.com",
    projectId: "login-f84d5",
    storageBucket: "login-f84d5.firebasestorage.app",
    messagingSenderId: "195370190149",
    appId: "1:195370190149:web:c71fc2cd459b799e156a2c"
  };

  const app = initializeApp(firebaseConfig);
  const auth = getAuth(app);
  const db = getFirestore(app);

 window.onload = () => {
  const patientForm = document.getElementById("patientForm");
  fileUpload.onchange = function () {
    profileImage.src = URL.createObjectURL(fileUpload.files[0]);
  }

  patientForm.addEventListener("submit",(e) => {
    e.preventDefault();
    if (!validateForm()) return;
    const email = document.getElementById("mail").value;
    const password = document.getElementById("password").value;

     createUserWithEmailAndPassword(auth, email, password)
    .then((userCredential) => {
   
     const user = userCredential.user;
      console.log(" logged in",user);
      window.location.href="/"
    })
    .catch((error) => {
    const errorCode = error.code;
    const errorMessage = error.message;
    alert(errorCode);
    alert(errorMessage);
    // ..
    });
    })

        function validateForm () {
                const password = document.getElementById("password").value;
                const confirmPassword = document.getElementById("confirm_password").value;
                const fileUpload = document.getElementById("fileUpload");
                const profileImage = document.getElementById("profileImage");
                
                if(password!=confirmPassword){
                    alert("Passwords do not match!");
                    return false;
                }
                else
                    return true;
                }

                
              }
            
async function addUser() {
try {
  const user = await addDoc(collection(db,"users"),{
    "name":"Lohiht",
    "age":19
  })
  console.log("added user",user.id)
}
catch(e){
  console.error("error",e)
}
}

