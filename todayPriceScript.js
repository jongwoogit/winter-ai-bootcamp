// 브라우저가 이 코드를 보는지 확인
console.log("자바스크립트가 실행되었습니다!");
alert("자바스크립트 작동 확인!"); // 화면에 팝업이 뜨는지 확인하세요.

async function updateDashboard() {
    console.log("[진단] 데이터 fetch 시도 중...");
    try {
        const res = await fetch('ui_indicators_realtime.json?t=' + Date.now());
        console.log(" [진단] 서버 응답 상태:", res.status);

        if (!res.ok) throw new Error("파일을 찾을 수 없습니다 (404)");

        const data = await res.json();
        console.log("[진단] 데이터 수신 성공:", data);

        // 화면 업데이트 및 로그 남기기
        document.getElementById('rt-date').innerText = data.date;
        //document.getElementById('rt-round').innerText = data.action_count + " (" + data.date + ")";
        document.getElementById('rt-spread-val').innerText = data.indicators.spread.display_value;
        document.getElementById('rt-spread-bar').style.width = data.indicators.spread.bar_score + "%";

        document.getElementById('rt-premium-val').innerText = data.indicators.premium.display_value;
        document.getElementById('rt-premium-bar').style.width = data.indicators.premium.bar_score + "%";

        document.getElementById('rt-mean-val').innerText = data.indicators.mean_price.display_value;
        document.getElementById('rt-mean-bar').style.width = data.indicators.mean_price.bar_score + "%";

        document.getElementById('rt-comment').innerText = data.comment;

        console.log("[진단] UI 업데이트가 완료되었습니다!");

    } catch (err) {
        console.error("[진단] 에러 발생 원인:", err);
        document.getElementById('rt-comment').innerText = "에러: " + err.message;
    }
}
updateDashboard();