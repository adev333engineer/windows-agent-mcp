Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$resultPath = Join-Path $PSScriptRoot "winforms_uia_result.json"

$form = New-Object System.Windows.Forms.Form
$form.Text = "Windows IA Control - Banco UIA"
$form.Size = New-Object System.Drawing.Size(720, 520)
$form.StartPosition = "Manual"
$form.Location = New-Object System.Drawing.Point(160, 140)

$font = New-Object System.Drawing.Font("Segoe UI", 10)
$form.Font = $font

# 1. TextBoxes for MultiEdit(labels=...)
$lbl1 = New-Object System.Windows.Forms.Label
$lbl1.Text = "Campo_UIA_1"
$lbl1.Location = New-Object System.Drawing.Point(20, 20)
$lbl1.AutoSize = $true
$form.Controls.Add($lbl1)

$txt1 = New-Object System.Windows.Forms.TextBox
$txt1.Name = "Input_UIA_1"
$txt1.AccessibleName = "Input_UIA_1"
$txt1.Text = "OLD_1"
$txt1.Location = New-Object System.Drawing.Point(160, 18)
$txt1.Size = New-Object System.Drawing.Size(260, 26)
$form.Controls.Add($txt1)

$lbl2 = New-Object System.Windows.Forms.Label
$lbl2.Text = "Campo_UIA_2"
$lbl2.Location = New-Object System.Drawing.Point(20, 60)
$lbl2.AutoSize = $true
$form.Controls.Add($lbl2)

$txt2 = New-Object System.Windows.Forms.TextBox
$txt2.Name = "Input_UIA_2"
$txt2.AccessibleName = "Input_UIA_2"
$txt2.Text = "OLD_2"
$txt2.Location = New-Object System.Drawing.Point(160, 58)
$txt2.Size = New-Object System.Drawing.Size(260, 26)
$form.Controls.Add($txt2)

# 2. MultiExtended ListBox for MultiSelect(labels=..., press_ctrl=True)
$lblList = New-Object System.Windows.Forms.Label
$lblList.Text = "Lista MultiSelect (Ctrl):"
$lblList.Location = New-Object System.Drawing.Point(20, 105)
$lblList.AutoSize = $true
$form.Controls.Add($lblList)

$listBox = New-Object System.Windows.Forms.ListBox
$listBox.Name = "Lista_UIA"
$listBox.AccessibleName = "Lista_UIA"
$listBox.SelectionMode = [System.Windows.Forms.SelectionMode]::MultiExtended
$listBox.Location = New-Object System.Drawing.Point(20, 130)
$listBox.Size = New-Object System.Drawing.Size(280, 130)
[void]$listBox.Items.Add("Item_Alpha")
[void]$listBox.Items.Add("Item_Beta")
[void]$listBox.Items.Add("Item_Gamma")
[void]$listBox.Items.Add("Item_Delta")
$form.Controls.Add($listBox)

# 3. Delayed enable button for WaitFor(condition="element_enabled")
$statusLabel = New-Object System.Windows.Forms.Label
$statusLabel.Text = "Estado: esperando"
$statusLabel.Location = New-Object System.Drawing.Point(340, 200)
$statusLabel.AutoSize = $true
$form.Controls.Add($statusLabel)

$btnTarget = New-Object System.Windows.Forms.Button
$btnTarget.Text = "Accion UIA Lista"
$btnTarget.Location = New-Object System.Drawing.Point(340, 155)
$btnTarget.Size = New-Object System.Drawing.Size(170, 34)
$btnTarget.Enabled = $false
$btnTarget.Add_Click({
    $statusLabel.Text = "Estado: UIA ejecutado"
})
$form.Controls.Add($btnTarget)

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 1200
$timer.Add_Tick({
    $timer.Stop()
    $btnTarget.Enabled = $true
    $statusLabel.Text = "Estado: habilitado"
})

$btnEnable = New-Object System.Windows.Forms.Button
$btnEnable.Text = "Activar Boton UIA"
$btnEnable.Location = New-Object System.Drawing.Point(340, 110)
$btnEnable.Size = New-Object System.Drawing.Size(170, 34)
$btnEnable.Add_Click({
    $statusLabel.Text = "Estado: activando..."
    $timer.Start()
})
$form.Controls.Add($btnEnable)

# 4. Save & Close
$btnSave = New-Object System.Windows.Forms.Button
$btnSave.Text = "Guardar UIA JSON"
$btnSave.Location = New-Object System.Drawing.Point(20, 300)
$btnSave.Size = New-Object System.Drawing.Size(160, 36)
$btnSave.Add_Click({
    $selected = @()
    foreach ($item in $listBox.SelectedItems) {
        $selected += [string]$item
    }
    $data = @{
        input_1 = $txt1.Text
        input_2 = $txt2.Text
        selected_items = $selected
        status = $statusLabel.Text
        target_enabled = $btnTarget.Enabled
    }
    $data | ConvertTo-Json -Depth 3 | Set-Content -Path $resultPath -Encoding UTF8
    $statusLabel.Text = "Estado: JSON guardado"
})
$form.Controls.Add($btnSave)

$btnClose = New-Object System.Windows.Forms.Button
$btnClose.Text = "Cerrar Banco UIA"
$btnClose.Location = New-Object System.Drawing.Point(200, 300)
$btnClose.Size = New-Object System.Drawing.Size(160, 36)
$btnClose.Add_Click({ $form.Close() })
$form.Controls.Add($btnClose)

[void]$form.ShowDialog()
