// STARLIGHT 클라우드 설정
// - firebase: 파이어베이스 콘솔 → 프로젝트 설정 → 내 앱(웹)에 나오는 firebaseConfig 값을 그대로 붙여 넣으세요.
//   (이 값은 원래 웹페이지에 공개되는 값이라 저장소에 올려도 괜찮아요. 실제 보호는 Firestore 보안 규칙이 해요.)
// - adminEmail: 곡을 추가·수정·삭제할 수 있는 관리자 구글 계정
// - repo / branch: 음원·썸네일·영상 파일을 올릴 GitHub 저장소
// firebase.apiKey가 비어 있으면 클라우드 없이 지금처럼 브라우저 안에서만 곡을 추가하는 로컬 모드로 동작해요.
window.BD_CONFIG = {
  firebase: {
    apiKey: "AIzaSyATdsamR4a4VK_UZ56ZLfgtFB8ghVjDpyw",
    authDomain: "beatdrop-7d70d.firebaseapp.com",
    projectId: "beatdrop-7d70d",
    storageBucket: "beatdrop-7d70d.firebasestorage.app",
    messagingSenderId: "372083760229",
    appId: "1:372083760229:web:7cdf8777181189444eba8c",
    // 멀티플레이용 Realtime Database 주소 (비어 있으면 멀티플레이 버튼이 안내만 보여줘요)
    databaseURL: "https://beatdrop-7d70d-default-rtdb.asia-southeast1.firebasedatabase.app"
  },
  adminEmail: "tpwls8953@gmail.com",
  repo: "hsj8953/beatdrop",
  branch: "main",
  mediaDir: "media"
};
