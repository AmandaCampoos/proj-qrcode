/*
====================================================
QR DA SALA
Gerador de QR Codes por sala
====================================================
*/


/*
----------------------------------------------------
ELEMENTOS DA INTERFACE
----------------------------------------------------
*/

const salaIdInput =
    document.getElementById("sala-id");

const salaNomeInput =
    document.getElementById("sala-nome");

const generateButton =
    document.getElementById("generate-button");

const qrResult =
    document.getElementById("qr-result");

const qrRoomName =
    document.getElementById("qr-room-name");

const qrContainer =
    document.getElementById("qrcode");

const downloadButton =
    document.getElementById("download-button");


/*
----------------------------------------------------
GERAÇÃO DO QR CODE
----------------------------------------------------

O QR Code contém a URL da página de registro
acrescida do identificador da sala.

Exemplo:

index.html?sala=1
----------------------------------------------------
*/

generateButton.addEventListener(
    "click",
    function () {

        /*
            Recupera os dados informados.
        */

        const salaId =
            salaIdInput.value.trim();

        const salaNome =
            salaNomeInput.value.trim();


        /*
            Validação básica.
        */

        if (!salaId) {

            alert(
                "Informe o ID da sala."
            );

            return;

        }


        if (!salaNome) {

            alert(
                "Informe o nome da sala."
            );

            return;

        }


        /*
            Monta a URL que será armazenada
            dentro do QR Code.

            O caminho é relativo para funcionar
            tanto localmente quanto após o deploy.
        */

        const url =
            `${window.location.origin}/frontend/index.html?sala=${salaId}`;


        /*
            Remove um QR Code anterior antes
            de gerar um novo.
        */

        qrContainer.innerHTML = "";


        /*
            Gera o QR Code no navegador.
        */

        new QRCode(
            qrContainer,
            {
                text: url,

                width: 220,

                height: 220,

                correctLevel:
                    QRCode.CorrectLevel.H
            }
        );


        /*
            Atualiza as informações apresentadas
            ao usuário.
        */

        qrRoomName.textContent =
            salaNome;


        /*
            Exibe a área de resultado.
        */

        qrResult.hidden = false;


        /*
            Armazena a URL para que possa ser
            utilizada posteriormente no download.
        */

        qrResult.dataset.url =
            url;

    }
);


/*
----------------------------------------------------
DOWNLOAD DO QR CODE
----------------------------------------------------

O QRCode.js gera o código utilizando um elemento
canvas. O navegador permite transformar esse
canvas em uma imagem PNG.
----------------------------------------------------
*/

downloadButton.addEventListener(
    "click",
    function () {

        const canvas =
            qrContainer.querySelector("canvas");


        if (!canvas) {

            alert(
                "Gere o QR Code antes de realizar o download."
            );

            return;

        }


        /*
            Converte o canvas para PNG.
        */

        const image =
            canvas.toDataURL(
                "image/png"
            );


        /*
            Cria temporariamente um link
            para iniciar o download.
        */

        const link =
            document.createElement("a");


        link.href =
            image;


        link.download =
            `qr-sala-${salaIdInput.value}.png`;


        link.click();

    }
);