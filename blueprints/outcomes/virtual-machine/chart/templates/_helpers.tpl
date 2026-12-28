{{- /* Release names may contain dots; Azure machine names on Linux are safest without them. */ -}}
{{- define "vm.name" -}}
{{- .Release.Name | replace "." "-" | trunc 53 | trimSuffix "-" -}}
{{- end -}}

{{- /*
The resource group's name in Azure. It is unique per subscription, not per namespace, and Azure Service Operator adopts a
group that already exists: a plain release name could take over somebody else's group and delete it with everything in it.
*/ -}}
{{- define "vm.groupName" -}}
{{- $id := printf "%s/%s" .Release.Namespace .Release.Name -}}
{{- printf "krateo-%s-%s" (include "vm.name" .) (sha256sum $id | trunc 10) -}}
{{- end -}}

{{- define "vm.meta" -}}
name: {{ include "vm.name" . }}
namespace: {{ .Release.Namespace }}
labels:
  app.kubernetes.io/managed-by: {{ .Release.Service }}
  app.kubernetes.io/part-of: azure-virtual-machine
  krateo.io/composition: {{ .Release.Name | trunc 63 | trimSuffix "-" }}
{{- end -}}

{{- define "vm.tags" -}}
tags:
  krateo-composition: {{ printf "%s/%s" .Release.Namespace .Release.Name | quote }}
{{- end -}}
